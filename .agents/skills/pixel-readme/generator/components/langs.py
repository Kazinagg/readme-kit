"""
Language breakdown bar component (Modern, Pixel, Sketch).

Data sources (priority order):
  1. explicit `items` (CSV "Python:68.4,TypeScript:18.2", dict of counts, or list of dicts)
  2. GitHub API `fetch_repo_languages(repo)` when `auto_fetch=True` and `repo` is provided
  3. sandboxed local directory scan (`path="."`, sandboxed to `root_dir`)
  4. deterministic default sample breakdown
"""
import fnmatch
import os
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    measure_sans_text_width,
    clamp_sans_text_to_width,
)
from generator.github_api import fetch_repo_languages
from generator.components.filetree import DEFAULT_IGNORE
from generator.components.base import (
    escape_xml,
    validate_svg,
    MODERN_BASE_STYLES,
    render_modern_defs,
    render_modern_chassis,
    render_modern_pill,
    render_modern_block_header,
    PIXEL_BASE_STYLES,
    resolve_pixel_flavor,
    render_pixel_chassis,
    render_pixel_block_header,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_sketch_chassis,
    render_sketch_block_header,
    render_rough_rect,
    render_rough_line,
    render_rough_circle,
)

LANG_COLORS: Dict[str, str] = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Rust": "#DEA584",
    "Go": "#00ADD8",
    "C++": "#F34B7D",
    "C": "#555555",
    "C#": "#178600",
    "Java": "#B07219",
    "Kotlin": "#A97BFF",
    "Swift": "#F05138",
    "Ruby": "#701516",
    "PHP": "#4F5D95",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "SCSS": "#C6538C",
    "Shell": "#89E051",
    "Bash": "#89E051",
    "Dart": "#00B4AB",
    "Zig": "#EC915C",
    "Vue": "#41B883",
    "Svelte": "#FF3E00",
    "Lua": "#000080",
    "R": "#198CE7",
    "Julia": "#A270BA",
    "Elixir": "#6E4A7E",
    "Scala": "#C22D40",
    "SQL": "#E38C00",
    "Dockerfile": "#384D54",
    "YAML": "#CB171E",
    "JSON": "#292929",
    "Markdown": "#083FA1",
    "Other": "#8B949E",
}

_LANG_COLORS_LOWER = {k.lower(): (k, v) for k, v in LANG_COLORS.items()}

EXT_TO_LANG: Dict[str, str] = {
    ".py": "Python",
    ".pyw": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".rs": "Rust",
    ".go": "Go",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".hh": "C++",
    ".c": "C",
    ".h": "C",
    ".cs": "C#",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".swift": "Swift",
    ".rb": "Ruby",
    ".php": "PHP",
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SCSS",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".dart": "Dart",
    ".zig": "Zig",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".lua": "Lua",
    ".r": "R",
    ".jl": "Julia",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".scala": "Scala",
    ".sql": "SQL",
    ".md": "Markdown",
    ".yaml": "YAML",
    ".yml": "YAML",
}


def _color_for_lang(name: str, fallback: str = "#8B949E") -> str:
    low = str(name or "").strip().lower()
    if low == "cpp":
        return LANG_COLORS["C++"]
    if low in _LANG_COLORS_LOWER:
        return _LANG_COLORS_LOWER[low][1]
    return fallback


def _default_langs() -> List[Dict[str, Any]]:
    return [
        {"name": "Python", "percent": 64.2, "color": LANG_COLORS["Python"]},
        {"name": "TypeScript", "percent": 21.5, "color": LANG_COLORS["TypeScript"]},
        {"name": "CSS", "percent": 8.8, "color": LANG_COLORS["CSS"]},
        {"name": "HTML", "percent": 5.5, "color": LANG_COLORS["HTML"]},
    ]


def _normalize_lang_entries(entries: List[Dict[str, Any]], limit: int = 6) -> List[Dict[str, Any]]:
    cleaned: List[Dict[str, Any]] = []
    for e in entries:
        name = str(e.get("name") or "").strip()
        if not name:
            continue
        try:
            val = float(e.get("value", 0.0))
        except (TypeError, ValueError):
            continue
        if val <= 0:
            continue
        col = e.get("color") or _color_for_lang(name)
        cleaned.append({"name": name, "value": val, "color": str(col)})

    if not cleaned:
        return []

    cleaned.sort(key=lambda x: x["value"], reverse=True)
    lim = max(1, int(limit or 6))

    if len(cleaned) > lim:
        if lim >= 2:
            top = cleaned[: lim - 1]
            rest_val = sum(x["value"] for x in cleaned[lim - 1 :])
            if rest_val > 0:
                top.append({"name": "Other", "value": rest_val, "color": LANG_COLORS["Other"]})
            cleaned = top
        else:
            cleaned = cleaned[:1]

    total = sum(x["value"] for x in cleaned)
    if total <= 0:
        return []

    result: List[Dict[str, Any]] = []
    running = 0.0
    for i, item in enumerate(cleaned):
        if i == len(cleaned) - 1:
            pct = max(0.0, round(100.0 - running, 1))
        else:
            pct = round((item["value"] / total) * 100.0, 1)
            running += pct
        result.append({"name": item["name"], "percent": pct, "color": item["color"]})
    return result


def parse_langs_items(raw: Any, limit: int = 6) -> List[Dict[str, Any]]:
    """
    Parses language breakdown from CSV string, dict of byte counts, or list of dicts.
    Normalizes values to percentages summing to 100.0% and rolls tail entries into 'Other'.
    """
    if raw is None or raw == "":
        return []

    entries: List[Dict[str, Any]] = []
    if isinstance(raw, dict):
        for k, v in raw.items():
            entries.append({"name": str(k), "value": v, "color": _color_for_lang(str(k))})
    elif isinstance(raw, (list, tuple)):
        for it in raw:
            if isinstance(it, dict):
                nm = it.get("name") or it.get("lang") or it.get("label") or ""
                vl = it.get("percent")
                if vl is None:
                    vl = it.get("value")
                if vl is None:
                    vl = it.get("bytes", 0)
                if isinstance(vl, str):
                    vl = vl.strip().rstrip("%")
                entries.append({"name": nm, "value": vl, "color": it.get("color") or _color_for_lang(nm)})
            elif isinstance(it, str) and ":" in it:
                k, v = it.split(":", 1)
                entries.append({"name": k.strip(), "value": v.strip().rstrip("%"), "color": _color_for_lang(k.strip())})
    elif isinstance(raw, str):
        for chunk in raw.split(","):
            chunk = chunk.strip()
            if not chunk or ":" not in chunk:
                continue
            k, v = chunk.split(":", 1)
            entries.append({"name": k.strip(), "value": v.strip().rstrip("%"), "color": _color_for_lang(k.strip())})

    return _normalize_lang_entries(entries, limit=limit)


def _is_ignored(name: str, patterns: List[str]) -> bool:
    for pat in patterns:
        if fnmatch.fnmatch(name, pat) or fnmatch.fnmatch(name.lower(), pat.lower()):
            return True
    return False


def scan_local_languages(path: str = ".", root_dir: Optional[str] = None, limit: int = 6) -> List[Dict[str, Any]]:
    """
    Scans a local directory for programming language distribution by file bytes.
    Strictly sandboxed inside root_dir to prevent path traversal.
    """
    base_real = os.path.realpath(root_dir or os.getcwd())
    candidate = path if os.path.isabs(path) else os.path.join(base_real, path or ".")
    target_real = os.path.realpath(candidate)
    try:
        if os.path.commonpath([base_real, target_real]) != base_real:
            return []
    except ValueError:
        return []

    if not os.path.isdir(target_real):
        return []

    ignore_patterns = list(DEFAULT_IGNORE) + ["assets"]
    counts: Dict[str, int] = {}
    files_seen = 0
    max_files = 5000

    for dirpath, dirnames, filenames in os.walk(target_real):
        dirnames[:] = [d for d in dirnames if not _is_ignored(d, ignore_patterns)]
        for fn in filenames:
            if files_seen >= max_files:
                break
            if _is_ignored(fn, ignore_patterns):
                continue
            if fn == "Dockerfile":
                lang = "Dockerfile"
            else:
                _, ext = os.path.splitext(fn)
                lang = EXT_TO_LANG.get(ext.lower())
            if not lang:
                continue
            full = os.path.join(dirpath, fn)
            try:
                sz = os.path.getsize(full)
            except OSError:
                continue
            if sz > 0:
                counts[lang] = counts.get(lang, 0) + sz
                files_seen += 1
        if files_seen >= max_files:
            break

    return parse_langs_items(counts, limit=limit) if counts else []


def _resolve_langs(items, repo, path, root_dir, auto_fetch, limit):
    if items is not None and items != "":
        parsed = parse_langs_items(items, limit=limit)
        if parsed:
            return parsed

    if auto_fetch and repo:
        try:
            api_langs, err = fetch_repo_languages(repo)
        except Exception:
            api_langs, err = None, "error"
        if api_langs and not err:
            parsed = parse_langs_items(api_langs, limit=limit)
            if parsed:
                return parsed

    if path:
        scanned = scan_local_languages(path=path, root_dir=root_dir, limit=limit)
        if scanned:
            return scanned

    return _default_langs()


def _allocate_segments(langs: List[Dict[str, Any]], total_slots: int) -> List[int]:
    if not langs or total_slots <= 0:
        return []
    raw = [(l["percent"] / 100.0) * total_slots for l in langs]
    alloc = [max(1, int(r)) if l["percent"] > 0 else 0 for r, l in zip(raw, langs)]
    # Ensure exact sum without exceeding total_slots
    while sum(alloc) > total_slots:
        # Take from largest > 1
        idx = max((i for i, a in enumerate(alloc) if a > 1), key=lambda i: alloc[i], default=-1)
        if idx < 0:
            break
        alloc[idx] -= 1
    while sum(alloc) < total_slots:
        diffs = [(raw[i] - alloc[i], i) for i in range(len(alloc))]
        diffs.sort(reverse=True)
        alloc[diffs[0][1]] += 1
    return alloc


def _render_modern_langs(c, css_vars, langs, title, subtitle, width):
    prim, panel, border = c["primary"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    bg = c["bg"]

    cols = 2 if len(langs) <= 2 else 3
    rows = (len(langs) + cols - 1) // cols
    pad_x = 24
    bar_y = 60
    bar_h = 12
    bar_w = width - pad_x * 2
    legend_top = bar_y + bar_h + 24
    row_h = 26
    height = legend_top + rows * row_h + 18
    prefix = "modern-langs"

    # Build clipped bar segments
    segs = []
    cur_x = 0.0
    for i, lg in enumerate(langs):
        seg_w = (bar_w - cur_x) if i == len(langs) - 1 else (lg["percent"] / 100.0) * bar_w
        if seg_w <= 0:
            continue
        segs.append(
            f'<rect x="{cur_x:.2f}" y="0" width="{seg_w:.2f}" height="{bar_h}" fill="{escape_xml(lg["color"])}"/>'
        )
        if i > 0:
            segs.append(
                f'<line x1="{cur_x:.2f}" y1="0" x2="{cur_x:.2f}" y2="{bar_h}" stroke="{bg}" stroke-width="1.5"/>'
            )
        cur_x += seg_w

    pill_text = escape_xml(f"{len(langs)} {'lang' if len(langs) == 1 else 'langs'}")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, subtitle or "", c, x=20, y=18, max_width=width - pill_w - 60)

    col_w = (width - pad_x * 2) / cols
    legend_items = []
    for i, lg in enumerate(langs):
        r = i // cols
        col = i % cols
        lx = pad_x + col * col_w
        ly = legend_top + r * row_h
        pct_str = f"{lg['percent']:.1f}%"
        pct_w = measure_mono_text_width(pct_str, 11)
        name_avail = max(40.0, col_w - pct_w - 42)
        name_disp = clamp_sans_text_to_width(escape_xml(lg["name"]), name_avail, 11.5)
        name_w = measure_sans_text_width(name_disp, 11.5)
        legend_items.append(
            f'<g transform="translate({lx:.1f}, {ly:.1f})">'
            f'<circle cx="6" cy="8" r="4.5" fill="{escape_xml(lg["color"])}"/>'
            f'<text x="18" y="12" fill="{text_main}" font-size="11.5" font-weight="600" class="font-sans">{name_disp}</text>'
            f'<text x="{24 + name_w:.1f}" y="12" fill="{text_dim}" font-size="11" class="font-mono">{pct_str}</text>'
            f'</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{MODERN_BASE_STYLES}
    </style>
{render_modern_defs(c, prefix)}
    <clipPath id="{prefix}-bar-clip">
      <rect x="0" y="0" width="{bar_w}" height="{bar_h}" rx="6"/>
    </clipPath>
  </defs>
  {render_modern_chassis(width, height, prefix, bg)}
  {header}
  {pill}
  <g transform="translate({pad_x}, {bar_y})" clip-path="url(#{prefix}-bar-clip)">
    <rect x="0" y="0" width="{bar_w}" height="{bar_h}" fill="{panel}"/>
    {"".join(segs)}
  </g>
  <rect x="{pad_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="none" stroke="{border}" stroke-width="0.8" stroke-opacity="0.5"/>
  {"".join(legend_items)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_pixel_langs(flavor, c, css_vars, langs, title, subtitle, width):
    panel, border = c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    bg = c["bg"]

    cols = 2 if len(langs) <= 2 else 3
    rows = (len(langs) + cols - 1) // cols
    pad_x = 20
    bar_y = 54
    bar_h = 14
    bar_w = width - pad_x * 2
    legend_top = bar_y + bar_h + 24
    row_h = 26
    height = legend_top + rows * row_h + 18

    slot_w = 5
    slot_gap = 2
    step = slot_w + slot_gap
    total_slots = max(len(langs), (bar_w - 6) // step)
    alloc = _allocate_segments(langs, total_slots)

    blocks = []
    slot_idx = 0
    for lg, count in zip(langs, alloc):
        col = escape_xml(lg["color"])
        for _ in range(count):
            bx = pad_x + 4 + slot_idx * step
            if bx + slot_w <= width - pad_x - 2:
                blocks.append(f'<rect x="{bx}" y="{bar_y + 3}" width="{slot_w}" height="{bar_h - 6}" fill="{col}"/>')
            slot_idx += 1

    header = render_pixel_block_header(
        title, subtitle or "", flavor, c, width,
        right_tag=f"{len(langs)} LANGS",
    )

    col_w = (width - pad_x * 2) / cols
    legend_items = []
    for i, lg in enumerate(langs):
        r = i // cols
        col = i % cols
        lx = pad_x + col * col_w
        ly = legend_top + r * row_h
        pct_str = f"{lg['percent']:.1f}%"
        pct_w = measure_mono_text_width(pct_str, 10.5)
        name_avail = max(40.0, col_w - pct_w - 36)
        name_disp = clamp_text_to_width(escape_xml(lg["name"].upper()), name_avail, 10.5)
        name_w = measure_mono_text_width(name_disp, 10.5)
        legend_items.append(
            f'<g transform="translate({lx:.1f}, {ly:.1f})">'
            f'<rect x="0" y="3" width="8" height="8" fill="{escape_xml(lg["color"])}"/>'
            f'<text x="15" y="11" fill="{text_main}" font-size="10.5" font-weight="700" class="font-px-mono">{name_disp}</text>'
            f'<text x="{22 + name_w:.1f}" y="11" fill="{text_dim}" font-size="10.5" class="font-px-mono">{pct_str}</text>'
            f'</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  <rect x="{pad_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" fill="{bg}" stroke="{border}" stroke-width="1"/>
  {"".join(blocks)}
  {"".join(legend_items)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_langs(c, css_vars, langs, title, subtitle, width):
    text_main, text_dim = c["text_main"], c["text_dim"]
    bg, border = c["bg"], c["border"]

    cols = 2 if len(langs) <= 2 else 3
    rows = (len(langs) + cols - 1) // cols
    pad_x = 24
    bar_y = 58
    bar_h = 18
    bar_w = width - pad_x * 2
    legend_top = bar_y + bar_h + 26
    row_h = 28
    height = legend_top + rows * row_h + 20
    prefix = "sketch-langs"

    angles = [45, -45, 90, 20, -25, 0]
    pattern_defs = []
    segs = []
    dividers = []
    cur_x = float(pad_x)
    for i, lg in enumerate(langs):
        seg_w = (pad_x + bar_w - cur_x) if i == len(langs) - 1 else (lg["percent"] / 100.0) * bar_w
        if seg_w <= 0:
            continue
        col = escape_xml(lg["color"])
        pid = f"{prefix}-pat-{i}"
        ang = angles[i % len(angles)]
        if i % 3 == 1:
            pattern_defs.append(
                f'    <pattern id="{pid}" width="8" height="8" patternTransform="rotate({ang} 0 0)" patternUnits="userSpaceOnUse">'
                f'<line x1="0" y1="0" x2="0" y2="8" stroke="{col}" stroke-width="1.3" stroke-opacity="0.7"/>'
                f'<line x1="0" y1="0" x2="8" y2="0" stroke="{col}" stroke-width="1.1" stroke-opacity="0.5"/></pattern>'
            )
        else:
            pattern_defs.append(
                f'    <pattern id="{pid}" width="7" height="7" patternTransform="rotate({ang} 0 0)" patternUnits="userSpaceOnUse">'
                f'<line x1="0" y1="0" x2="0" y2="7" stroke="{col}" stroke-width="1.6" stroke-opacity="0.75"/></pattern>'
            )
        segs.append(
            f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="{col}" fill-opacity="0.32"/>'
            f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="url(#{pid})"/>'
        )
        if i > 0:
            dividers.append(
                render_rough_line(cur_x, bar_y, cur_x, bar_y + bar_h, border, stroke_width=1.2, jitter=0.5, double_stroke=False, seed=400 + i)
            )
        cur_x += seg_w

    bar_frame = render_rough_rect(pad_x, bar_y, bar_w, bar_h, border, stroke_width=1.3, fill="none", rx=4, seed=410, overshoot=2.0)
    header = render_sketch_block_header(title, subtitle or "", c, width, right_tag=f"{len(langs)} langs", seed=420)

    col_w = (width - pad_x * 2) / cols
    legend_items = []
    for i, lg in enumerate(langs):
        r = i // cols
        col = i % cols
        lx = pad_x + col * col_w
        ly = legend_top + r * row_h
        pct_str = f"{lg['percent']:.1f}%"
        pct_w = measure_sans_text_width(pct_str, 11)
        name_avail = max(40.0, col_w - pct_w - 40)
        name_disp = clamp_sans_text_to_width(escape_xml(lg["name"]), name_avail, 12)
        name_w = measure_sans_text_width(name_disp, 12)
        dot = render_rough_circle(cx=6, cy=8, r=5, stroke=border, stroke_width=1.0, fill=escape_xml(lg["color"]), seed=430 + i)
        legend_items.append(
            f'<g transform="translate({lx:.1f}, {ly:.1f})">'
            f'{dot}'
            f'<text x="18" y="12" fill="{text_main}" font-size="12" font-weight="700" class="font-sketch">{name_disp}</text>'
            f'<text x="{26 + name_w:.1f}" y="12" fill="{text_dim}" font-size="11" class="font-sketch">{pct_str}</text>'
            f'</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
{chr(10).join(pattern_defs)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=405, tape=True)}
  {header}
  {"".join(segs)}
  {"".join(dividers)}
  {bar_frame}
  {"".join(legend_items)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_langs(
    items=None,
    repo: Optional[str] = None,
    path: Optional[str] = None,
    root_dir: Optional[str] = None,
    auto_fetch: bool = False,
    limit: int = 6,
    title: str = "LANGUAGES",
    subtitle: Optional[str] = None,
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a language distribution bar SVG in Modern, Pixel, or Sketch style."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    try:
        lim = max(1, min(int(limit or 6), 12))
    except (TypeError, ValueError):
        lim = 6
    try:
        w = max(320, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    langs = _resolve_langs(items, repo, path, root_dir, bool(auto_fetch), lim)
    sub = subtitle if subtitle is not None else (repo if repo else None)

    if style_name == "modern":
        return _render_modern_langs(c, css_vars, langs, title, sub, w)
    if style_name == "sketch":
        return _render_sketch_langs(c, css_vars, langs, title, sub, w)
    return _render_pixel_langs(resolve_pixel_flavor(theme_name), c, css_vars, langs, title, sub, w)
