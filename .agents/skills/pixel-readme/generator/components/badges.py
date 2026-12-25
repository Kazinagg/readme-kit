"""
Auto badge strip component (Modern, Pixel, Sketch).

Combines multiple GitHub stats (stars, forks, version, release, license, issues, watchers)
and/or custom label:value:url badges into a single aligned SVG strip.
Compiler also supports clickable="true" to emit individual <a href><img/></a> chips.
"""
import re
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    measure_sans_text_width,
    clamp_sans_text_to_width,
)
from generator.github_api import fetch_github_stat
from generator.components.base import (
    escape_xml,
    validate_svg,
    MODERN_BASE_STYLES,
    PIXEL_BASE_STYLES,
    resolve_pixel_flavor,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_rough_rect,
    render_rough_line,
    render_rough_star,
)

_BUILTIN_GH_STATS = {"stars", "forks", "version", "release", "license", "issues", "watchers"}
_URL_SUFFIX_RE = re.compile(r"^(.*?):(https?://.+|#.+|/.+)$")


def resolve_badge_items(items: Any = None, repo: Optional[str] = None, auto_fetch: bool = False) -> List[Dict[str, Any]]:
    """
    Resolves badge entries from CSV string or list of strings/dicts.
    Supports built-in GitHub stat keys and custom 'label:value:url' / 'label:value' entries.
    """
    clean_repo = (repo or "Kazinagg/readme-kit").strip().strip("/")
    raw_list: List[Any] = []
    if items is None or items == "":
        raw_list = ["stars", "forks", "version", "license"]
    elif isinstance(items, str):
        raw_list = [c.strip() for c in items.split(",") if c.strip()]
    elif isinstance(items, (list, tuple)):
        raw_list = list(items)
    else:
        raw_list = [str(items)]

    resolved: List[Dict[str, Any]] = []
    for entry in raw_list:
        if isinstance(entry, dict):
            kind = str(entry.get("kind") or entry.get("github") or "").strip().lower()
            if kind in _BUILTIN_GH_STATS:
                st_text, st_url = fetch_github_stat(clean_repo, kind, auto_fetch=bool(auto_fetch))
                resolved.append({"text": st_text, "url": entry.get("url") or st_url, "kind": kind})
                continue
            txt = str(entry.get("text") or "").strip()
            if not txt and entry.get("label") and entry.get("value"):
                txt = f"{entry['label']}: {entry['value']}"
            elif not txt and entry.get("label"):
                txt = str(entry["label"])
            if txt:
                resolved.append({"text": txt, "url": entry.get("url") or None, "kind": "custom"})
            continue

        s = str(entry or "").strip()
        if not s:
            continue
        low = s.lower()
        if low in _BUILTIN_GH_STATS:
            st_text, st_url = fetch_github_stat(clean_repo, low, auto_fetch=bool(auto_fetch))
            resolved.append({"text": st_text, "url": st_url, "kind": low})
            continue

        url = None
        head = s
        m = _URL_SUFFIX_RE.match(s)
        if m:
            head = m.group(1).strip()
            url = m.group(2).strip()

        if head.lower() in _BUILTIN_GH_STATS:
            st_text, st_url = fetch_github_stat(clean_repo, head.lower(), auto_fetch=bool(auto_fetch))
            resolved.append({"text": st_text, "url": url or st_url, "kind": head.lower()})
        elif ":" in head:
            lbl, val = head.split(":", 1)
            resolved.append({"text": f"{lbl.strip()}: {val.strip()}", "url": url, "kind": "custom"})
        else:
            resolved.append({"text": head, "url": url, "kind": "custom"})

    return resolved if resolved else [
        {"text": "★ STARS", "url": f"https://github.com/{clean_repo}/stargazers", "kind": "stars"},
        {"text": "LICENSE: MIT", "url": f"https://github.com/{clean_repo}", "kind": "license"},
    ]


def _badge_dimensions(text: str, style_name: str, height: int = 26) -> int:
    raw = str(text or "").strip()
    if ":" in raw:
        lbl, val = raw.split(":", 1)
        lbl = lbl.strip()
        val = val.strip()
        if style_name == "pixel":
            w = int(measure_mono_text_width(lbl.upper(), 9.5) + measure_mono_text_width(val, 10) + 34)
        else:
            w = int(measure_sans_text_width(lbl, 10) + measure_sans_text_width(val, 10.5) + 38)
        return max(60, min(w, 320))
    if style_name == "pixel":
        w = int(measure_mono_text_width(raw.upper(), 10) + 30)
    else:
        w = int(measure_sans_text_width(raw, 10.5) + 34)
    return max(52, min(w, 320))


def _render_single_badge(text: str, w: int, h: int, style_name: str, flavor: str, c: dict, seed: int = 600) -> str:
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    rx = h // 2
    raw = str(text or "").strip()

    if ":" in raw:
        lbl_raw, val_raw = raw.split(":", 1)
        lbl_raw = lbl_raw.strip()
        val_raw = val_raw.strip()
        if style_name == "modern":
            lbl_w = min(measure_sans_text_width(lbl_raw, 10), w * 0.5)
            mid = int(max(28, min(w - 28, lbl_w + 18)))
            lbl = clamp_sans_text_to_width(escape_xml(lbl_raw), max(16.0, mid - 10), 10)
            val = clamp_sans_text_to_width(escape_xml(val_raw), max(16.0, w - mid - 10), 10.5)
            return (
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx - 1}" fill="{bg}" stroke="{border}" stroke-width="1.1"/>'
                f'<path d="M 1 {rx} Q 1 1 {rx} 1 L {mid} 1 L {mid} {h - 1} L {rx} {h - 1} Q 1 {h - 1} 1 {h - rx} Z" fill="{panel}"/>'
                f'<line x1="{mid}" y1="1" x2="{mid}" y2="{h - 1}" stroke="{border}" stroke-width="1"/>'
                f'<text x="{mid / 2.0:.1f}" y="{h // 2 + 4}" fill="{text_dim}" font-size="10" font-weight="600" text-anchor="middle" class="font-sans">{lbl}</text>'
                f'<text x="{mid + (w - mid) / 2.0:.1f}" y="{h // 2 + 4}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-sans">{val}</text>'
            )
        if style_name == "sketch":
            lbl_w = min(measure_sans_text_width(lbl_raw, 10), w * 0.5)
            mid = int(max(28, min(w - 28, lbl_w + 18)))
            lbl = clamp_sans_text_to_width(escape_xml(lbl_raw), max(16.0, mid - 10), 10)
            val = clamp_sans_text_to_width(escape_xml(val_raw), max(16.0, w - mid - 10), 10.5)
            outer = render_rough_rect(1, 1, w - 2, h - 2, stroke=border, stroke_width=1.2, fill=bg, rx=6, seed=seed, overshoot=1.8)
            div = render_rough_line(mid, 2, mid, h - 2, stroke=border, stroke_width=1.0, jitter=0.5, double_stroke=False, seed=seed + 2)
            return (
                f'{outer}<rect x="2" y="2" width="{max(4, mid - 3)}" height="{h - 4}" rx="4" fill="{panel}"/>{div}'
                f'<text x="{mid / 2.0:.1f}" y="{h // 2 + 4}" fill="{text_dim}" font-size="10" font-weight="600" text-anchor="middle" class="font-sketch">{lbl}</text>'
                f'<text x="{mid + (w - mid) / 2.0:.1f}" y="{h // 2 + 4}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-sketch">{val}</text>'
            )
        # pixel
        lbl_w = min(measure_mono_text_width(lbl_raw.upper(), 9.5), w * 0.5)
        mid = int(max(28, min(w - 28, lbl_w + 16)))
        lbl = clamp_text_to_width(escape_xml(lbl_raw.upper()), max(16.0, mid - 8), 9.5)
        val = clamp_text_to_width(escape_xml(val_raw), max(16.0, w - mid - 8), 10)
        if flavor == "tactical":
            ch = 5
            hull = f'<polygon points="{ch},1 {w - ch},1 {w - 1},{ch} {w - 1},{h - ch} {w - ch},{h - 1} {ch},{h - 1} 1,{h - ch} 1,{ch}" fill="{panel}" stroke="{prim}" stroke-width="1.2"/>'
        elif flavor == "minimal":
            hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
        else:
            hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{prim}" stroke-width="1.2"/><rect x="1" y="1" width="3" height="3" fill="{acc}"/>'
        return (
            f'{hull}<line x1="{mid}" y1="2" x2="{mid}" y2="{h - 2}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{mid / 2.0:.1f}" y="{h // 2 + 3.5:.1f}" fill="{text_dim}" font-size="9.5" font-weight="700" text-anchor="middle" class="font-px-mono">{lbl}</text>'
            f'<text x="{mid + (w - mid) / 2.0:.1f}" y="{h // 2 + 3.5:.1f}" fill="{prim}" font-size="10" font-weight="700" text-anchor="middle" class="font-px-mono">{val}</text>'
        )

    # Single-segment badge
    if style_name == "modern":
        txt = clamp_sans_text_to_width(escape_xml(raw), max(20.0, w - 26), 10.5)
        return (
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx - 1}" fill="{panel}" stroke="{border}" stroke-width="1.1"/>'
            f'<circle cx="12" cy="{h // 2}" r="3" fill="{prim}"/>'
            f'<text x="{w / 2.0 + 4:.1f}" y="{h // 2 + 4}" fill="{text_main}" font-size="10.5" font-weight="600" text-anchor="middle" class="font-sans">{txt}</text>'
        )
    if style_name == "sketch":
        txt = clamp_sans_text_to_width(escape_xml(raw), max(20.0, w - 26), 10.5)
        outer = render_rough_rect(1, 1, w - 2, h - 2, stroke=acc, stroke_width=1.2, fill=panel, rx=6, seed=seed, overshoot=1.8)
        star = render_rough_star(cx=12, cy=h // 2, r=3.2, fill=prim, stroke=prim, seed=seed + 3)
        return (
            f'{outer}{star}'
            f'<text x="{w / 2.0 + 4:.1f}" y="{h // 2 + 4}" fill="{text_main}" font-size="10.5" font-weight="600" text-anchor="middle" class="font-sketch">{txt}</text>'
        )
    # pixel
    txt = clamp_text_to_width(escape_xml(raw.upper()), max(20.0, w - 20), 10)
    if flavor == "tactical":
        ch = 5
        hull = f'<polygon points="{ch},1 {w - ch},1 {w - 1},{ch} {w - 1},{h - ch} {w - ch},{h - 1} {ch},{h - 1} 1,{h - ch} 1,{ch}" fill="{panel}" stroke="{prim}" stroke-width="1.2"/>'
    elif flavor == "minimal":
        hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{border}" stroke-width="1"/><line x1="1" y1="1" x2="{w - 1}" y2="1" stroke="{prim}" stroke-width="1.8"/>'
    else:
        hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{prim}" stroke-width="1.2"/><rect x="4" y="{h // 2 - 2}" width="4" height="4" fill="{acc}"/>'
    return f'{hull}<text x="{w / 2.0 + (3 if flavor == "cyberpunk" else 0):.1f}" y="{h // 2 + 3.5:.1f}" fill="{text_main}" font-size="10" font-weight="700" text-anchor="middle" class="font-px-mono">{txt}</text>'


def generate_badges(
    items: Any = None,
    repo: Optional[str] = None,
    auto_fetch: bool = False,
    chip_type: str = "closed",
    align: str = "center",
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a single composite SVG badge strip with clean wrapping and alignment."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    flavor = resolve_pixel_flavor(theme_name)
    try:
        w = max(320, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    badges = resolve_badge_items(items=items, repo=repo, auto_fetch=bool(auto_fetch))
    h = 26
    gap_x = 10
    gap_y = 8
    pad_x = 14
    max_row_w = w - pad_x * 2

    rows: List[List[Dict[str, Any]]] = []
    cur_row: List[Dict[str, Any]] = []
    cur_w = 0
    for b in badges:
        bw = _badge_dimensions(b["text"], style_name, h)
        entry = dict(b, w=bw)
        needed = bw if not cur_row else gap_x + bw
        if cur_row and cur_w + needed > max_row_w:
            rows.append(cur_row)
            cur_row = [entry]
            cur_w = bw
        else:
            cur_row.append(entry)
            cur_w += needed
    if cur_row:
        rows.append(cur_row)

    pad_y = 8
    total_h = pad_y * 2 + len(rows) * h + (len(rows) - 1) * gap_y
    al = str(align or "center").lower()

    parts = []
    for ri, row in enumerate(rows):
        row_w = sum(x["w"] for x in row) + gap_x * max(0, len(row) - 1)
        if al == "left":
            sx = float(pad_x)
        elif al == "right":
            sx = max(float(pad_x), w - pad_x - row_w)
        else:
            sx = max(float(pad_x), (w - row_w) / 2.0)
        ry = pad_y + ri * (h + gap_y)
        for bi, b in enumerate(row):
            inner = _render_single_badge(b["text"], b["w"], h, style_name, flavor, c, seed=620 + ri * 30 + bi * 7)
            parts.append(f'<g transform="translate({sx:.1f}, {ry:.1f})">{inner}</g>')
            sx += b["w"] + gap_x

    if style_name == "modern":
        extra_css = MODERN_BASE_STYLES
        extra_defs = ""
        sr = ""
    elif style_name == "sketch":
        extra_css = SKETCH_BASE_STYLES
        extra_defs = render_sketch_defs(c, "badges-sk")
        sr = ""
    else:
        extra_css = PIXEL_BASE_STYLES
        extra_defs = ""
        sr = ' shape-rendering="crispEdges"'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {total_h}" width="100%" height="100%"{sr}>
  <defs>
    <style>
      {css_vars}
{extra_css}
    </style>
{extra_defs}
  </defs>
  {"".join(parts)}
</svg>"""
    validate_svg(svg)
    return svg
