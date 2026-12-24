"""
Project directory tree component (Modern geometry).

Two input paths:
  * text    - hand-written tree (2/4-space indentation or pasted `tree` output with ├── └── │)
  * path    - auto-scan of a local directory (sandboxed to root_dir)
"""
import fnmatch
import os
import re
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    clamp_sans_text_to_width,
)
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
    render_rough_line,
)

DEFAULT_IGNORE = [
    ".git", "node_modules", "__pycache__", ".venv", "venv", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".idea", ".vscode", "dist", "build", ".next", ".DS_Store", "*.pyc",
    ".pixel-cache.json", "generated", ".tox", "*.egg-info", "coverage", ".coverage",
]

_GLYPHS = set("│├└─┬┼|`")
_LINE_RE = re.compile(r'^((?:(?:[│|]|\s)\s{2,3})*)((?:[├└|`+](?:──|─|--|-)+\s?)?)(.*)$')
_COMMENT_RE = re.compile(r'\s+(?:#|//|<--?|←)\s?(.*)$')


def _split_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in str(value).split(",") if v.strip()]


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------
def parse_tree_text(text: str) -> Dict[str, Any]:
    """
    Parses a hand-written tree into {"root": str|None, "nodes": [...]}.
    Node: {"name", "depth", "is_dir", "comment", "highlight", "path"}.
    """
    raw_lines = [ln.expandtabs(4).rstrip() for ln in str(text or "").splitlines()]
    raw_lines = [ln for ln in raw_lines if ln.strip() and not ln.strip().startswith("```")]
    if not raw_lines:
        return {"root": None, "nodes": []}

    glyph_mode = any(ch in _GLYPHS for ln in raw_lines for ch in ln[:40] if ch in "├└│")

    parsed = []
    for ln in raw_lines:
        comment = ""
        m_c = _COMMENT_RE.search(ln)
        if m_c:
            comment = m_c.group(1).strip()
            ln = ln[:m_c.start()].rstrip()
        if glyph_mode:
            m = _LINE_RE.match(ln)
            col = len(m.group(1)) + len(m.group(2)) if m else 0
            name = (m.group(3) if m else ln).strip()
        else:
            col = len(ln) - len(ln.lstrip(" "))
            name = ln.strip()
            if name.startswith(("- ", "* ")):
                name = name[2:].strip()
        if not name:
            continue
        highlight = False
        if comment.endswith(("*", "★")):
            comment = comment[:-1].rstrip()
            highlight = True
        for mark in (" *", " ★", "★"):
            if name.endswith(mark):
                name = name[: -len(mark)].rstrip()
                highlight = True
        parsed.append({"col": col, "name": name, "comment": comment, "highlight": highlight})

    if not parsed:
        return {"root": None, "nodes": []}

    if glyph_mode:
        for p in parsed:
            p["depth"] = p["col"] // 4
    else:
        indents = sorted({p["col"] for p in parsed if p["col"] > 0})
        unit = indents[0] if indents else 2
        for p in parsed:
            p["depth"] = p["col"] // max(1, unit)

    # Detect single root line ("project/") with every other line nested under it
    root = None
    if len(parsed) > 1 and parsed[0]["depth"] == 0 and all(p["depth"] >= 1 for p in parsed[1:]):
        root = parsed[0]["name"].rstrip("/")
        parsed = parsed[1:]
    min_depth = min(p["depth"] for p in parsed)

    nodes = []
    stack: List[str] = []
    prev_depth = -1
    for i, p in enumerate(parsed):
        depth = p["depth"] - min_depth
        depth = min(depth, prev_depth + 1)  # never skip levels
        prev_depth = depth
        nxt_depth = (parsed[i + 1]["depth"] - min_depth) if i + 1 < len(parsed) else -1
        is_dir = p["name"].endswith("/") or nxt_depth > depth
        name = p["name"].rstrip("/")
        stack = stack[:depth] + [name]
        nodes.append({
            "name": name,
            "depth": depth,
            "is_dir": is_dir,
            "comment": p["comment"],
            "highlight": p["highlight"],
            "path": "/".join(stack),
        })
    return {"root": root, "nodes": nodes}


def _is_ignored(name: str, patterns: List[str]) -> bool:
    return any(fnmatch.fnmatch(name, pat) for pat in patterns)


def scan_directory(
    root_dir: str,
    path: str = ".",
    depth: int = 2,
    ignore: Any = None,
    limit: int = 0,
    show_hidden: bool = True,
) -> Dict[str, Any]:
    """
    Scans path (relative to root_dir) into tree nodes.
    Raises ValueError when path escapes root_dir (no traversal outside the project).
    """
    root_real = os.path.realpath(root_dir or os.getcwd())
    target = os.path.realpath(os.path.join(root_real, path or "."))
    try:
        inside = os.path.commonpath([root_real, target]) == root_real
    except ValueError:
        inside = False
    if not inside:
        raise ValueError(f"filetree path '{path}' resolves outside of project root")
    if not os.path.isdir(target):
        raise ValueError(f"filetree path '{path}' is not a directory")

    patterns = list(DEFAULT_IGNORE) + _split_list(ignore)
    max_depth = max(1, min(int(depth or 2), 8))
    per_dir = max(0, int(limit or 0))
    nodes: List[Dict[str, Any]] = []

    def walk(abs_dir: str, rel_parts: List[str], level: int) -> None:
        try:
            names = os.listdir(abs_dir)
        except OSError:
            return
        entries = []
        for nm in names:
            if _is_ignored(nm, patterns):
                continue
            if not show_hidden and nm.startswith("."):
                continue
            full = os.path.join(abs_dir, nm)
            if os.path.islink(full):
                continue
            entries.append((not os.path.isdir(full), nm.lower(), nm, full))
        entries.sort()
        shown = entries[:per_dir] if per_dir else entries
        for is_file, _, nm, full in shown:
            is_dir = not is_file
            nodes.append({
                "name": nm,
                "depth": level,
                "is_dir": is_dir,
                "comment": "",
                "highlight": False,
                "path": "/".join(rel_parts + [nm]),
            })
            if is_dir and level + 1 < max_depth:
                walk(full, rel_parts + [nm], level + 1)
        hidden_count = len(entries) - len(shown)
        if hidden_count > 0:
            nodes.append({"name": f"+{hidden_count} more", "depth": level, "is_dir": False,
                          "comment": "", "highlight": False, "path": "", "more": True})

    walk(target, [], 0)
    root_label = os.path.basename(target) or os.path.basename(root_real) or "."
    return {"root": root_label, "nodes": nodes}


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def _render_modern_filetree(c, css_vars, nodes, root, title, width, max_rows):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    if not nodes:
        nodes = [{"name": "README.md", "depth": 0, "is_dir": False, "comment": "", "highlight": False, "path": "README.md"}]

    n_dirs = sum(1 for n in nodes if n.get("is_dir") and not n.get("more"))
    n_files = sum(1 for n in nodes if not n.get("is_dir") and not n.get("more"))

    max_rows = max(3, int(max_rows or 40))
    if len(nodes) > max_rows:
        extra = len(nodes) - (max_rows - 1)
        nodes = nodes[: max_rows - 1] + [{"name": f"+{extra} more entries", "depth": 0, "is_dir": False,
                                           "comment": "", "highlight": False, "path": "", "more": True}]

    row_h = 22
    top = 64
    x0 = 30
    indent = 18
    fs = 11.5
    height = top + len(nodes) * row_h + 24

    # Name / comment columns
    def name_x(n):
        return x0 + n["depth"] * indent + 20

    def disp_name(n):
        return n["name"] + ("/" if n.get("is_dir") else "")

    has_comments = any(n.get("comment") for n in nodes)
    max_end = max(name_x(n) + measure_mono_text_width(disp_name(n), fs) for n in nodes)
    comment_x = int(min(max(max_end + 36, 280), width * 0.62)) if has_comments else width

    pill_text = escape_xml(f"{n_dirs} dirs · {n_files} files")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, (root + "/") if root else "", c, max_width=width - pill_w - 70)

    rows_svg: List[str] = []
    hl_bg_svg: List[str] = []
    guides: List[str] = []

    # Vertical guides: from each directory row to its last descendant row
    for i, n in enumerate(nodes):
        if not n.get("is_dir"):
            continue
        last = None
        for j in range(i + 1, len(nodes)):
            if nodes[j]["depth"] <= n["depth"]:
                break
            if nodes[j]["depth"] == n["depth"] + 1:
                last = j
        if last is not None:
            gx = x0 + n["depth"] * indent + 7
            y1 = top + i * row_h + row_h - 3
            y2 = top + last * row_h + row_h / 2
            guides.append(f'<line x1="{gx}" y1="{y1}" x2="{gx}" y2="{y2:.1f}" stroke="{border}" stroke-width="1" opacity="0.9"/>')

    from generator.icons import get_tech_icon_svg
    folder_icon = get_tech_icon_svg("folder")
    file_icon = get_tech_icon_svg("file")

    for i, n in enumerate(nodes):
        ry = top + i * row_h
        cy = ry + row_h / 2
        nx = name_x(n)
        ix = nx - 19

        if n.get("more"):
            label = escape_xml(n["name"])
            rows_svg.append(
                f'<text x="{nx}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" font-style="italic" class="font-sans">… {label}</text>'
            )
            continue

        if n.get("highlight"):
            hl_bg_svg.append(
                f'<rect x="16" y="{ry + 1}" width="{width - 32}" height="{row_h - 2}" rx="6" fill="{panel}"/>'
                f'<rect x="16" y="{ry + 5}" width="3" height="{row_h - 10}" rx="1.5" fill="{prim}"/>'
            )

        is_dir = n.get("is_dir")
        icon = folder_icon if is_dir else file_icon
        icon_col = prim if is_dir else (acc if n.get("highlight") else text_dim)
        rows_svg.append(
            f'<g transform="translate({ix}, {cy - 7:.1f}) scale(0.7)" color="{icon_col}">{icon}</g>'
        )

        avail = (comment_x - nx - 22) if n.get("comment") else (width - nx - 30)
        nm = clamp_text_to_width(escape_xml(disp_name(n)), max(40, avail), fs)
        weight = "600" if (is_dir or n.get("highlight")) else "400"
        col = text_main if (is_dir or n.get("highlight")) else text_main
        rows_svg.append(
            f'<text x="{nx}" y="{cy + 4:.1f}" fill="{col}" font-size="{fs}" font-weight="{weight}" class="font-mono">{nm}</text>'
        )

        if n.get("comment"):
            end_x = nx + measure_mono_text_width(nm, fs)
            if comment_x - end_x > 24:
                rows_svg.append(
                    f'<line x1="{end_x + 8:.1f}" y1="{cy:.1f}" x2="{comment_x - 10}" y2="{cy:.1f}" stroke="{border}" '
                    f'stroke-width="1" stroke-dasharray="1 4" stroke-linecap="round" opacity="0.65"/>'
                )
            cm = clamp_sans_text_to_width(escape_xml(n["comment"]), width - comment_x - 30, 11)
            rows_svg.append(
                f'<text x="{comment_x}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" class="font-sans">{cm}</text>'
            )

    prefix = "modern-filetree"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
{render_modern_defs(c, prefix)}
    <style>
      {css_vars}
{MODERN_BASE_STYLES}
    </style>
  </defs>
  {render_modern_chassis(width, height, prefix, bg)}
  {header}
  {pill}
  <line x1="20" y1="54" x2="{width - 20}" y2="54" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>
  {''.join(hl_bg_svg)}
  {''.join(guides)}
  {''.join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _prepare_filetree_nodes(nodes, max_rows):
    if not nodes:
        nodes = [{"name": "README.md", "depth": 0, "is_dir": False, "comment": "", "highlight": False, "path": "README.md"}]
    n_dirs = sum(1 for n in nodes if n.get("is_dir") and not n.get("more"))
    n_files = sum(1 for n in nodes if not n.get("is_dir") and not n.get("more"))
    max_rows = max(3, int(max_rows or 40))
    if len(nodes) > max_rows:
        extra = len(nodes) - (max_rows - 1)
        nodes = nodes[: max_rows - 1] + [{"name": f"+{extra} more entries", "depth": 0, "is_dir": False,
                                           "comment": "", "highlight": False, "path": "", "more": True}]
    return nodes, n_dirs, n_files


def _render_pixel_filetree(flavor, c, css_vars, nodes, root, title, width, max_rows):
    from generator.icons import get_tech_icon_svg
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    title_front = c.get("title_front", prim)

    nodes, n_dirs, n_files = _prepare_filetree_nodes(nodes, max_rows)
    row_h, top, x0, indent, fs = 22, 58, 26, 18, 11.5
    height = top + len(nodes) * row_h + 22

    def name_x(n):
        return x0 + n["depth"] * indent + 20

    def disp_name(n):
        return n["name"] + ("/" if n.get("is_dir") else "")

    has_comments = any(n.get("comment") for n in nodes)
    max_end = max(name_x(n) + measure_mono_text_width(disp_name(n), fs) for n in nodes)
    comment_x = int(min(max(max_end + 36, 280), width * 0.62)) if has_comments else width

    header = render_pixel_block_header(
        title, (root + "/") if root else "", flavor, c, width,
        right_tag=f"{n_dirs} DIRS · {n_files} FILES", y=28,
    )
    folder_icon = get_tech_icon_svg("folder")
    file_icon = get_tech_icon_svg("file")

    hl_bg, guides, rows_svg = [], [], []
    for i, n in enumerate(nodes):
        if not n.get("is_dir"):
            continue
        last = None
        for j in range(i + 1, len(nodes)):
            if nodes[j]["depth"] <= n["depth"]:
                break
            if nodes[j]["depth"] == n["depth"] + 1:
                last = j
        if last is not None:
            gx = x0 + n["depth"] * indent + 7
            guides.append(f'<line x1="{gx}" y1="{top + i * row_h + row_h - 3}" x2="{gx}" y2="{top + last * row_h + row_h / 2:.1f}" stroke="{border}" stroke-width="1"/>')

    for i, n in enumerate(nodes):
        ry = top + i * row_h
        cy = ry + row_h / 2
        nx, ix = name_x(n), name_x(n) - 19
        if n.get("more"):
            rows_svg.append(f'<text x="{nx}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" class="font-px-mono">... {escape_xml(n["name"])}</text>')
            continue
        if n.get("highlight"):
            hl_bg.append(f'<rect x="14" y="{ry + 1}" width="{width - 28}" height="{row_h - 2}" fill="{bg}" stroke="{prim}" stroke-width="1" stroke-opacity="0.5"/><rect x="14" y="{ry + 1}" width="3" height="{row_h - 2}" fill="{prim}"/>')
        is_dir = n.get("is_dir")
        icon = folder_icon if is_dir else file_icon
        icol = prim if is_dir else (acc if n.get("highlight") else text_dim)
        rows_svg.append(f'<g transform="translate({ix}, {cy - 7:.1f}) scale(0.7)" color="{icol}">{icon}</g>')
        avail = (comment_x - nx - 22) if n.get("comment") else (width - nx - 26)
        nm = clamp_text_to_width(escape_xml(disp_name(n)), max(40, avail), fs)
        rows_svg.append(f'<text x="{nx}" y="{cy + 4:.1f}" fill="{title_front if (is_dir or n.get("highlight")) else text_main}" font-size="{fs}" font-weight="{"700" if (is_dir or n.get("highlight")) else "400"}" class="font-px-mono">{nm}</text>')
        if n.get("comment"):
            end_x = nx + measure_mono_text_width(nm, fs)
            if comment_x - end_x > 24:
                rows_svg.append(f'<line x1="{end_x + 8:.1f}" y1="{cy:.1f}" x2="{comment_x - 10}" y2="{cy:.1f}" stroke="{border}" stroke-width="1" stroke-dasharray="1 4" opacity="0.7"/>')
            cm = clamp_text_to_width(escape_xml(f"# {n['comment']}"), width - comment_x - 24, 11)
            rows_svg.append(f'<text x="{comment_x}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" class="font-px-mono">{cm}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  <line x1="16" y1="46" x2="{width - 16}" y2="46" stroke="{border}" stroke-width="1" stroke-dasharray="4 3"/>
  {''.join(hl_bg)}
  {''.join(guides)}
  {''.join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_filetree(c, css_vars, nodes, root, title, width, max_rows):
    from generator.icons import get_tech_icon_svg
    prim, acc = c["primary"], c["accent"]
    border = c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    nodes, n_dirs, n_files = _prepare_filetree_nodes(nodes, max_rows)
    row_h, top, x0, indent, fs = 23, 64, 30, 18, 11.5
    height = top + len(nodes) * row_h + 24

    def name_x(n):
        return x0 + n["depth"] * indent + 20

    def disp_name(n):
        return n["name"] + ("/" if n.get("is_dir") else "")

    has_comments = any(n.get("comment") for n in nodes)
    max_end = max(name_x(n) + measure_mono_text_width(disp_name(n), fs) for n in nodes)
    comment_x = int(min(max(max_end + 36, 280), width * 0.62)) if has_comments else width

    prefix = "filetreeSketch"
    header = render_sketch_block_header(
        title, (root + "/") if root else "", c, width,
        right_tag=f"{n_dirs} dirs · {n_files} files", seed=410,
    )
    sep = render_rough_line(20, 52, width - 20, 52, stroke=border, stroke_width=1.1, jitter=0.9, double_stroke=False, seed=415, opacity=0.6)
    folder_icon = get_tech_icon_svg("folder")
    file_icon = get_tech_icon_svg("file")

    hl_bg, guides, rows_svg = [], [], []
    for i, n in enumerate(nodes):
        if not n.get("is_dir"):
            continue
        last = None
        for j in range(i + 1, len(nodes)):
            if nodes[j]["depth"] <= n["depth"]:
                break
            if nodes[j]["depth"] == n["depth"] + 1:
                last = j
        if last is not None:
            gx = x0 + n["depth"] * indent + 7
            guides.append(render_rough_line(gx, top + i * row_h + row_h - 3, gx, top + last * row_h + row_h / 2, stroke=border, stroke_width=1.1, jitter=0.7, double_stroke=False, seed=420 + i, opacity=0.75))

    for i, n in enumerate(nodes):
        ry = top + i * row_h
        cy = ry + row_h / 2
        nx, ix = name_x(n), name_x(n) - 19
        if n.get("more"):
            rows_svg.append(f'<text x="{nx}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" class="font-sketch">… {escape_xml(n["name"])}</text>')
            continue
        if n.get("highlight"):
            hl_bg.append(
                f'<rect x="18" y="{ry + 1}" width="{width - 36}" height="{row_h - 2}" rx="4" fill="url(#{prefix}-hatch)" opacity="0.45"/>'
                + render_rough_line(18, ry + 3, 18, ry + row_h - 3, stroke=prim, stroke_width=2.6, jitter=0.5, double_stroke=False, seed=450 + i)
            )
        is_dir = n.get("is_dir")
        icon = folder_icon if is_dir else file_icon
        icol = prim if is_dir else (acc if n.get("highlight") else text_dim)
        rows_svg.append(f'<g transform="translate({ix}, {cy - 7:.1f}) scale(0.7)" color="{icol}">{icon}</g>')
        avail = (comment_x - nx - 22) if n.get("comment") else (width - nx - 28)
        nm = clamp_text_to_width(escape_xml(disp_name(n)), max(40, avail), fs)
        rows_svg.append(f'<text x="{nx}" y="{cy + 4:.1f}" fill="{prim if (is_dir or n.get("highlight")) else text_main}" font-size="{fs}" font-weight="{"700" if (is_dir or n.get("highlight")) else "400"}" class="font-sketch-mono">{nm}</text>')
        if n.get("comment"):
            end_x = nx + measure_mono_text_width(nm, fs)
            if comment_x - end_x > 24:
                rows_svg.append(f'<line x1="{end_x + 8:.1f}" y1="{cy:.1f}" x2="{comment_x - 10}" y2="{cy:.1f}" stroke="{border}" stroke-width="1" stroke-dasharray="2 4" opacity="0.5"/>')
            cm = clamp_sans_text_to_width(escape_xml(f"← {n['comment']}"), width - comment_x - 28, 11.5)
            rows_svg.append(f'<text x="{comment_x}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11.5" class="font-sketch">{cm}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=400)}
  {header}
  {sep}
  {''.join(hl_bg)}
  {''.join(guides)}
  {''.join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_filetree(
    entries: Any = None,
    text: Optional[str] = None,
    path: Optional[str] = None,
    root_dir: Optional[str] = None,
    depth: int = 2,
    ignore: Any = None,
    limit: int = 0,
    title: str = "PROJECT STRUCTURE",
    root_label: Optional[str] = None,
    highlight: Any = None,
    max_rows: int = 40,
    style=None, primary=None, accent=None, mode="auto", preset=None,
    width=850, tertiary=None, theme=None,
):
    """
    Renders a project directory tree in Modern, Pixel (cyberpunk/tactical/minimal), or Sketch.
    """
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(style=style_name, theme=theme_name, mode=mode, primary=primary,
                                accent=accent, preset=preset, tertiary=tertiary)

    if isinstance(entries, str) and text is None:
        text, entries = entries, None

    root = None
    if entries:
        nodes = [dict(n) for n in entries]
    elif text and str(text).strip():
        parsed = parse_tree_text(text)
        nodes, root = parsed["nodes"], parsed["root"]
    elif path:
        scanned = scan_directory(root_dir or os.getcwd(), path, depth=depth, ignore=ignore, limit=limit)
        nodes, root = scanned["nodes"], scanned["root"]
    else:
        nodes = []

    hl = _split_list(highlight)
    if hl:
        for n in nodes:
            p = n.get("path") or n.get("name", "")
            if any(p == h.strip("/") or n.get("name") == h.strip("/") for h in hl):
                n["highlight"] = True

    if style_name == "modern":
        return _render_modern_filetree(c, css_vars, nodes, root_label or root, title, int(width), max_rows)
    if style_name == "sketch":
        return _render_sketch_filetree(c, css_vars, nodes, root_label or root, title, int(width), max_rows)
    return _render_pixel_filetree(resolve_pixel_flavor(theme_name), c, css_vars, nodes, root_label or root, title, int(width), max_rows)
