"""
Architecture & pipeline diagram component (Modern geometry).

Supports two reliable layouts:
  * pipeline - horizontal flow nodes with arrows, edge labels, and Z-wrap for >5 nodes
  * layers   - stacked horizontal architecture bands with component pills and vertical arrows
"""
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    measure_sans_text_width,
    clamp_sans_text_to_width,
)
from generator.icons import get_tech_icon_svg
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
    render_pixel_card,
    render_pixel_block_header,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_sketch_chassis,
    render_sketch_block_header,
    render_rough_rect,
    render_rough_line,
    render_rough_arrow,
    render_rough_star,
)


def _truthy(val: Any, default: bool = False) -> bool:
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("1", "true", "yes", "on")


def _split_csv(val: Any) -> List[str]:
    if val is None:
        return []
    if isinstance(val, (list, tuple)):
        return [str(v).strip() for v in val if str(v).strip()]
    return [v.strip() for v in str(val).split(",") if v.strip()]


def _default_pipeline() -> List[Dict[str, Any]]:
    return [
        {"label": "Template", "sub": "README.template.md", "icon": "file"},
        {"label": "Compiler", "sub": "directives → kwargs", "icon": "code", "edge": "parse"},
        {"label": "SVG Engine", "sub": "style × theme", "icon": "layers", "highlight": True},
        {"label": "README.md", "sub": "assets/generated", "icon": "check"},
    ]


def _default_layers() -> List[Dict[str, Any]]:
    return [
        {"layer": "INTERFACES", "items": "HUD Studio, CLI, MCP Server"},
        {"layer": "CORE", "items": "Compiler, Theme Registry, Cache", "highlight": True},
        {"layer": "OUTPUT", "items": "SVG Assets, Compiled README.md"},
    ]


def _render_pipeline(c, css_vars, items, title, subtitle, animate, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    if not items:
        items = _default_pipeline()

    n = len(items)
    if n <= 5:
        per_row = max(1, n)
    else:
        per_row = 4

    rows = [items[i : i + per_row] for i in range(0, n, per_row)]
    num_rows = len(rows)

    pad_x = 26
    top = 74
    node_h = 84
    row_gap = 46
    conn_w = 46 if per_row <= 4 else 32
    avail_w = width - pad_x * 2
    node_w = (avail_w - (per_row - 1) * conn_w) / per_row
    node_w = max(110.0, node_w)

    # Edge labels: node[i].edge labels incoming arrow (i-1 -> i); node[0].edge falls back to 0 -> 1
    def _edge_label(global_idx_to: int) -> str:
        lbl = str(items[global_idx_to].get("edge") or "").strip()
        if not lbl and global_idx_to == 1:
            lbl = str(items[0].get("edge") or "").strip()
        return lbl

    height = top + num_rows * node_h + (num_rows - 1) * row_gap + 28
    prefix = "modern-flow"

    anim_css = ""
    dash_cls = ""
    if animate:
        anim_css = """
      @keyframes flowDash { to { stroke-dashoffset: -16; } }
      .flow-line { stroke-dasharray: 5 3; animation: flowDash 1.2s linear infinite; }"""
        dash_cls = ' class="flow-line"'

    pill_text = escape_xml(f"{n} {'stage' if n == 1 else 'stages'}")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, subtitle or "PIPELINE", c, max_width=width - pill_w - 70)

    svg_parts: List[str] = []
    global_idx = 0
    row_positions: List[List[tuple]] = []

    for r_idx, row in enumerate(rows):
        ry = top + r_idx * (node_h + row_gap)
        row_total_w = len(row) * node_w + (len(row) - 1) * conn_w
        rx_start = (width - row_total_w) / 2.0
        cur_positions = []

        for c_idx, node in enumerate(row):
            nx = rx_start + c_idx * (node_w + conn_w)
            cur_positions.append((nx, ry, node_w, node_h, global_idx))

            is_hl = _truthy(node.get("highlight"))
            label = str(node.get("label") or node.get("title") or f"Step {global_idx + 1}")
            sub = str(node.get("sub") or node.get("subtitle") or node.get("desc") or "")
            icon_key = node.get("icon")

            stroke_attr = f"url(#{prefix}-border-grad)" if is_hl else border
            stroke_w = "1.5" if is_hl else "1.1"
            fill_col = panel if not is_hl else bg
            top_bar = ""
            if is_hl:
                top_bar = (
                    f'<path d="M {nx + 12:.1f} {ry} L {nx + node_w - 12:.1f} {ry}" '
                    f'stroke="url(#{prefix}-accent-grad)" stroke-width="2" stroke-linecap="round"/>'
                )

            icon_markup = ""
            if icon_key:
                icon_svg = get_tech_icon_svg(str(icon_key))
                ix = nx + node_w / 2 - 12
                iy = ry + 13
                icon_markup = (
                    f'<rect x="{ix:.1f}" y="{iy:.1f}" width="24" height="24" rx="6" '
                    f'fill="{bg if not is_hl else panel}" stroke="{border}" stroke-width="0.8"/>'
                    f'<g transform="translate({ix + 4:.1f}, {iy + 4:.1f}) scale(0.8)" color="{prim if is_hl else acc}">{icon_svg}</g>'
                )
                label_y = ry + 54
                sub_y = ry + 70
            else:
                label_y = ry + (38 if sub else 46)
                sub_y = ry + 58

            l_disp = clamp_sans_text_to_width(escape_xml(label), node_w - 18, 12)
            s_disp = clamp_sans_text_to_width(escape_xml(sub), node_w - 16, 10) if sub else ""

            svg_parts.append(
                f"""  <g id="flow-node-{global_idx}">
    <rect x="{nx:.1f}" y="{ry}" width="{node_w:.1f}" height="{node_h}" rx="10" fill="{fill_col}" stroke="{stroke_attr}" stroke-width="{stroke_w}"/>
    {top_bar}
    {icon_markup}
    <text x="{nx + node_w / 2:.1f}" y="{label_y}" fill="{text_main}" font-size="12" font-weight="700" text-anchor="middle" class="font-sans">{l_disp}</text>
    {f'<text x="{nx + node_w / 2:.1f}" y="{sub_y}" fill="{text_dim}" font-size="10" text-anchor="middle" class="font-mono">{s_disp}</text>' if s_disp else ''}
  </g>"""
            )

            # Horizontal connector to next node in same row
            if c_idx > 0:
                px1 = nx - conn_w + 3
                px2 = nx - 6
                py = ry + node_h / 2
                svg_parts.append(
                    f'<line x1="{px1:.1f}" y1="{py:.1f}" x2="{px2:.1f}" y2="{py:.1f}" '
                    f'stroke="{text_dim}" stroke-width="1.4" opacity="0.8"{dash_cls}/>'
                    f'<polygon points="{px2 + 4:.1f},{py:.1f} {px2 - 3:.1f},{py - 4:.1f} {px2 - 3:.1f},{py + 4:.1f}" fill="{prim}"/>'
                )
                elbl = _edge_label(global_idx)
                if elbl:
                    e_clean = clamp_sans_text_to_width(escape_xml(elbl), conn_w + 26, 9)
                    ew = max(32, int(measure_sans_text_width(e_clean, 9) + 12))
                    emx = (px1 + px2) / 2 - ew / 2
                    svg_parts.append(
                        f'<rect x="{emx:.1f}" y="{py - 22:.1f}" width="{ew}" height="15" rx="7.5" fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
                        f'<text x="{(px1 + px2) / 2:.1f}" y="{py - 11.5:.1f}" fill="{text_dim}" font-size="9" font-weight="600" text-anchor="middle" class="font-sans">{e_clean}</text>'
                    )

            global_idx += 1

        row_positions.append(cur_positions)

    # Z-connectors between wrapped rows
    for r_idx in range(num_rows - 1):
        last_node = row_positions[r_idx][-1]
        first_next = row_positions[r_idx + 1][0]
        sx = last_node[0] + last_node[2]
        sy = last_node[1] + last_node[3] / 2
        ex = first_next[0]
        ey = first_next[1] + first_next[3] / 2
        mid_y = (last_node[1] + last_node[3] + first_next[1]) / 2
        gutter_r = min(width - 14, sx + 16)
        gutter_l = max(14, ex - 16)
        d = (
            f"M {sx + 2:.1f} {sy:.1f} L {gutter_r:.1f} {sy:.1f} L {gutter_r:.1f} {mid_y:.1f} "
            f"L {gutter_l:.1f} {mid_y:.1f} L {gutter_l:.1f} {ey:.1f} L {ex - 6:.1f} {ey:.1f}"
        )
        svg_parts.append(
            f'<path d="{d}" fill="none" stroke="{text_dim}" stroke-width="1.3" stroke-linejoin="round" opacity="0.75"{dash_cls}/>'
            f'<polygon points="{ex - 2:.1f},{ey:.1f} {ex - 9:.1f},{ey - 4:.1f} {ex - 9:.1f},{ey + 4:.1f}" fill="{prim}"/>'
        )
        elbl = _edge_label(first_next[4])
        if elbl:
            e_clean = clamp_sans_text_to_width(escape_xml(elbl), 120, 9.5)
            ew = max(40, int(measure_sans_text_width(e_clean, 9.5) + 14))
            svg_parts.append(
                f'<rect x="{width / 2 - ew / 2:.1f}" y="{mid_y - 8:.1f}" width="{ew}" height="16" rx="8" fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
                f'<text x="{width / 2:.1f}" y="{mid_y + 3:.1f}" fill="{text_dim}" font-size="9.5" font-weight="600" text-anchor="middle" class="font-sans">{e_clean}</text>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
{render_modern_defs(c, prefix)}
    <style>
      {css_vars}
{MODERN_BASE_STYLES}{anim_css}
    </style>
  </defs>
  {render_modern_chassis(width, height, prefix, bg)}
  {header}
  {pill}
  <line x1="20" y1="54" x2="{width - 20}" y2="54" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>
{chr(10).join(svg_parts)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_layers(c, css_vars, items, title, subtitle, animate, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    if not items:
        items = _default_layers()

    n = len(items)
    pad_x = 22
    band_w = width - pad_x * 2
    label_col_w = 148
    top = 68
    arrow_gap = 22
    prefix = "modern-flow"

    anim_css = ""
    dash_cls = ""
    if animate:
        anim_css = """
      @keyframes flowDash { to { stroke-dashoffset: -12; } }
      .flow-line { stroke-dasharray: 4 3; animation: flowDash 1.2s linear infinite; }"""
        dash_cls = ' class="flow-line"'

    # Pre-layout pills inside each layer band
    bands_svg: List[str] = []
    y_cursor = top
    for i, item in enumerate(items):
        layer_name = str(item.get("layer") or item.get("label") or item.get("title") or f"LAYER {i + 1}").upper()
        sub_items = _split_csv(item.get("items"))
        if not sub_items:
            raw_desc = str(item.get("desc") or item.get("sub") or "")
            sub_items = [raw_desc] if raw_desc else ["—"]
        is_hl = _truthy(item.get("highlight"))

        pills_area_x = pad_x + label_col_w + 16
        pills_area_w = band_w - label_col_w - 30
        pill_h = 28
        gap_x = 8
        gap_y = 8

        # Pack pills across lines inside band
        pill_rows: List[List[tuple]] = []
        curr_row: List[tuple] = []
        used = 0.0
        for si in sub_items:
            s_disp = clamp_sans_text_to_width(escape_xml(si), pills_area_w - 24, 11)
            pw = max(68.0, measure_sans_text_width(s_disp, 11) + 26)
            if curr_row and used + gap_x + pw > pills_area_w:
                pill_rows.append(curr_row)
                curr_row = []
                used = 0.0
            curr_row.append((s_disp, pw))
            used += pw + (gap_x if len(curr_row) > 1 else 0)
        if curr_row:
            pill_rows.append(curr_row)

        band_h = max(54, 24 + len(pill_rows) * pill_h + (len(pill_rows) - 1) * gap_y)
        stroke_col = f"url(#{prefix}-border-grad)" if is_hl else border
        stroke_w = "1.4" if is_hl else "1"
        left_strip = (
            f'<rect x="{pad_x}" y="{y_cursor + 10}" width="3" height="{band_h - 20}" rx="1.5" fill="{prim}"/>'
            if is_hl else ""
        )

        lname_disp = clamp_sans_text_to_width(escape_xml(layer_name), label_col_w - 24, 10.5)
        parts = [
            f'<rect x="{pad_x}" y="{y_cursor}" width="{band_w}" height="{band_h}" rx="10" fill="{panel}" stroke="{stroke_col}" stroke-width="{stroke_w}"/>',
            left_strip,
            f'<text x="{pad_x + 16}" y="{y_cursor + band_h / 2 + 4:.1f}" fill="{prim if is_hl else text_dim}" font-size="10.5" font-weight="700" letter-spacing="0.06em" class="font-sans">{lname_disp}</text>',
            f'<line x1="{pad_x + label_col_w}" y1="{y_cursor + 12}" x2="{pad_x + label_col_w}" y2="{y_cursor + band_h - 12}" stroke="{border}" stroke-width="1" opacity="0.7"/>',
        ]

        py_start = y_cursor + (band_h - (len(pill_rows) * pill_h + (len(pill_rows) - 1) * gap_y)) / 2
        for pr_idx, prow in enumerate(pill_rows):
            py = py_start + pr_idx * (pill_h + gap_y)
            px = pills_area_x
            # Stretch evenly if a single row fills nicely
            total_pw = sum(p[1] for p in prow) + gap_x * (len(prow) - 1)
            extra = (pills_area_w - total_pw) / len(prow) if len(pill_rows) == 1 and len(prow) <= 5 and total_pw < pills_area_w else 0
            for s_disp, pw in prow:
                fw = pw + extra
                parts.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{fw:.1f}" height="{pill_h}" rx="8" fill="{bg}" stroke="{acc if is_hl else border}" stroke-width="1"/>'
                    f'<text x="{px + fw / 2:.1f}" y="{py + 18:.1f}" fill="{text_main}" font-size="11" font-weight="600" text-anchor="middle" class="font-sans">{s_disp}</text>'
                )
                px += fw + gap_x

        bands_svg.append(f'  <g id="flow-layer-{i}">\n    ' + "\n    ".join(parts) + "\n  </g>")
        y_cursor += band_h

        if i < n - 1:
            ax = width / 2
            ay1 = y_cursor + 2
            ay2 = y_cursor + arrow_gap - 6
            bands_svg.append(
                f'  <line x1="{ax:.1f}" y1="{ay1}" x2="{ax:.1f}" y2="{ay2}" stroke="{text_dim}" stroke-width="1.3" opacity="0.8"{dash_cls}/>'
                f'  <polygon points="{ax:.1f},{ay2 + 4} {ax - 4:.1f},{ay2 - 2} {ax + 4:.1f},{ay2 - 2}" fill="{prim}"/>'
            )
            y_cursor += arrow_gap

    height = y_cursor + 22
    pill_text = escape_xml(f"{n} {'layer' if n == 1 else 'layers'}")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, subtitle or "LAYERS", c, max_width=width - pill_w - 70)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
{render_modern_defs(c, prefix)}
    <style>
      {css_vars}
{MODERN_BASE_STYLES}{anim_css}
    </style>
  </defs>
  {render_modern_chassis(width, height, prefix, bg)}
  {header}
  {pill}
  <line x1="20" y1="54" x2="{width - 20}" y2="54" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>
{chr(10).join(bands_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _edge_label_for(items: List[Dict[str, Any]], idx_to: int) -> str:
    lbl = str(items[idx_to].get("edge") or "").strip()
    if not lbl and idx_to == 1:
        lbl = str(items[0].get("edge") or "").strip()
    return lbl


def _render_pixel_pipeline(flavor, c, css_vars, items, title, subtitle, animate, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_dim = c["text_dim"]
    title_front = c.get("title_front", prim)

    if not items:
        items = _default_pipeline()
    n = len(items)
    per_row = max(1, n) if n <= 5 else 4
    rows = [items[i : i + per_row] for i in range(0, n, per_row)]
    num_rows = len(rows)

    pad_x, top, node_h, row_gap = 22, 68, 82, 44
    conn_w = 46 if per_row <= 4 else 32
    node_w = max(110.0, (width - pad_x * 2 - (per_row - 1) * conn_w) / per_row)
    height = top + num_rows * node_h + (num_rows - 1) * row_gap + 26

    anim_css = "\n      @keyframes flowDash { to { stroke-dashoffset: -16; } }\n      .flow-line { stroke-dasharray: 5 3; animation: flowDash 1.2s linear infinite; }" if animate else ""
    dash_cls = ' class="flow-line"' if animate else ""
    header = render_pixel_block_header(title, subtitle or "PIPELINE", flavor, c, width, right_tag=f"{n} {'STAGE' if n == 1 else 'STAGES'}", y=28)

    parts, global_idx, row_positions = [], 0, []
    for r_idx, row in enumerate(rows):
        ry = top + r_idx * (node_h + row_gap)
        row_total_w = len(row) * node_w + (len(row) - 1) * conn_w
        rx_start = (width - row_total_w) / 2.0
        cur_pos = []
        for c_idx, node in enumerate(row):
            nx = rx_start + c_idx * (node_w + conn_w)
            cur_pos.append((nx, ry, node_w, node_h, global_idx))
            is_hl = _truthy(node.get("highlight"))
            label = str(node.get("label") or node.get("title") or f"STEP {global_idx + 1}").upper()
            sub = str(node.get("sub") or node.get("subtitle") or node.get("desc") or "")
            icon_key = node.get("icon")

            hull = render_pixel_card(nx, ry, node_w, node_h, flavor, c, highlight=is_hl)
            icon_svg = ""
            if icon_key:
                ix, iy = nx + node_w / 2 - 12, ry + 11
                icon_svg = (
                    f'<rect x="{ix:.1f}" y="{iy:.1f}" width="24" height="24" fill="{bg}" stroke="{prim if is_hl else border}" stroke-width="1"/>'
                    f'<g transform="translate({ix + 4:.1f}, {iy + 4:.1f}) scale(0.8)" color="{prim if is_hl else acc}">{get_tech_icon_svg(str(icon_key))}</g>'
                )
                ly, sy = ry + 52, ry + 68
            else:
                ly, sy = ry + (36 if sub else 44), ry + 56

            l_disp = clamp_text_to_width(escape_xml(label), node_w - 18, 11.5)
            s_disp = clamp_text_to_width(escape_xml(sub), node_w - 16, 9.5) if sub else ""
            parts.append(
                f'  <g id="px-flow-node-{global_idx}">{hull}{icon_svg}'
                f'<text x="{nx + node_w / 2:.1f}" y="{ly}" fill="{title_front}" font-size="11.5" font-weight="700" text-anchor="middle" class="font-px-mono">{l_disp}</text>'
                + (f'<text x="{nx + node_w / 2:.1f}" y="{sy}" fill="{text_dim}" font-size="9.5" text-anchor="middle" class="font-px-mono">{s_disp}</text>' if s_disp else '')
                + '</g>'
            )
            if c_idx > 0:
                px1, px2, py = nx - conn_w + 3, nx - 6, ry + node_h / 2
                parts.append(
                    f'<line x1="{px1:.1f}" y1="{py:.1f}" x2="{px2:.1f}" y2="{py:.1f}" stroke="{prim}" stroke-width="1.5"{dash_cls}/>'
                    f'<polygon points="{px2 + 4:.1f},{py:.1f} {px2 - 3:.1f},{py - 4:.1f} {px2 - 3:.1f},{py + 4:.1f}" fill="{acc}"/>'
                )
                elbl = _edge_label_for(items, global_idx)
                if elbl:
                    ec = clamp_text_to_width(escape_xml(elbl.upper()), conn_w + 26, 9)
                    ew = max(34, int(measure_mono_text_width(ec, 9) + 10))
                    parts.append(
                        f'<rect x="{(px1 + px2) / 2 - ew / 2:.1f}" y="{py - 22:.1f}" width="{ew}" height="15" fill="{bg}" stroke="{border}" stroke-width="1"/>'
                        f'<text x="{(px1 + px2) / 2:.1f}" y="{py - 11.5:.1f}" fill="{text_dim}" font-size="9" font-weight="700" text-anchor="middle" class="font-px-mono">{ec}</text>'
                    )
            global_idx += 1
        row_positions.append(cur_pos)

    for r_idx in range(num_rows - 1):
        ln, fn = row_positions[r_idx][-1], row_positions[r_idx + 1][0]
        sx, sy = ln[0] + ln[2], ln[1] + ln[3] / 2
        ex, ey = fn[0], fn[1] + fn[3] / 2
        mid_y = (ln[1] + ln[3] + fn[1]) / 2
        gr, gl = min(width - 12, sx + 14), max(12, ex - 14)
        d = f"M {sx + 2:.1f} {sy:.1f} L {gr:.1f} {sy:.1f} L {gr:.1f} {mid_y:.1f} L {gl:.1f} {mid_y:.1f} L {gl:.1f} {ey:.1f} L {ex - 6:.1f} {ey:.1f}"
        parts.append(
            f'<path d="{d}" fill="none" stroke="{prim}" stroke-width="1.4"{dash_cls}/>'
            f'<polygon points="{ex - 2:.1f},{ey:.1f} {ex - 9:.1f},{ey - 4:.1f} {ex - 9:.1f},{ey + 4:.1f}" fill="{acc}"/>'
        )
        elbl = _edge_label_for(items, fn[4])
        if elbl:
            ec = clamp_text_to_width(escape_xml(elbl.upper()), 120, 9.5)
            ew = max(40, int(measure_mono_text_width(ec, 9.5) + 12))
            parts.append(
                f'<rect x="{width / 2 - ew / 2:.1f}" y="{mid_y - 8:.1f}" width="{ew}" height="16" fill="{bg}" stroke="{border}" stroke-width="1"/>'
                f'<text x="{width / 2:.1f}" y="{mid_y + 3:.1f}" fill="{text_dim}" font-size="9.5" font-weight="700" text-anchor="middle" class="font-px-mono">{ec}</text>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}{anim_css}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  <line x1="16" y1="46" x2="{width - 16}" y2="46" stroke="{border}" stroke-width="1" stroke-dasharray="4 3"/>
{chr(10).join(parts)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_pixel_layers(flavor, c, css_vars, items, title, subtitle, animate, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    if not items:
        items = _default_layers()
    n = len(items)
    pad_x, band_w, label_col_w, top, arrow_gap = 20, width - 40, 148, 62, 22
    anim_css = "\n      @keyframes flowDash { to { stroke-dashoffset: -12; } }\n      .flow-line { stroke-dasharray: 4 3; animation: flowDash 1.2s linear infinite; }" if animate else ""
    dash_cls = ' class="flow-line"' if animate else ""

    bands, y_cursor = [], top
    for i, item in enumerate(items):
        lname = str(item.get("layer") or item.get("label") or item.get("title") or f"LAYER {i + 1}").upper()
        sub_items = _split_csv(item.get("items")) or [str(item.get("desc") or item.get("sub") or "—")]
        is_hl = _truthy(item.get("highlight"))
        area_x, area_w, ph, gx, gy = pad_x + label_col_w + 14, band_w - label_col_w - 28, 26, 8, 8
        prows, crow, used = [], [], 0.0
        for si in sub_items:
            sd = clamp_text_to_width(escape_xml(si), area_w - 20, 10.5)
            pw = max(66.0, measure_mono_text_width(sd, 10.5) + 20)
            if crow and used + gx + pw > area_w:
                prows.append(crow)
                crow, used = [], 0.0
            crow.append((sd, pw))
            used += pw + (gx if len(crow) > 1 else 0)
        if crow:
            prows.append(crow)
        bh = max(52, 22 + len(prows) * ph + (len(prows) - 1) * gy)
        hull = render_pixel_card(pad_x, y_cursor, band_w, bh, flavor, c, highlight=is_hl)
        ln_disp = clamp_text_to_width(escape_xml(lname), label_col_w - 24, 10.5)
        bp = [
            hull,
            f'<text x="{pad_x + 14}" y="{y_cursor + bh / 2 + 4:.1f}" fill="{prim if is_hl else text_dim}" font-size="10.5" font-weight="700" class="font-px-mono">{ln_disp}</text>',
            f'<line x1="{pad_x + label_col_w}" y1="{y_cursor + 10}" x2="{pad_x + label_col_w}" y2="{y_cursor + bh - 10}" stroke="{border}" stroke-width="1"/>',
        ]
        py_s = y_cursor + (bh - (len(prows) * ph + (len(prows) - 1) * gy)) / 2
        for pr_i, prow in enumerate(prows):
            py, px = py_s + pr_i * (ph + gy), area_x
            total_pw = sum(p[1] for p in prow) + gx * (len(prow) - 1)
            extra = (area_w - total_pw) / len(prow) if len(prows) == 1 and len(prow) <= 5 and total_pw < area_w else 0
            for sd, pw in prow:
                fw = pw + extra
                bp.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{fw:.1f}" height="{ph}" fill="{bg}" stroke="{acc if is_hl else border}" stroke-width="1"/>'
                    f'<text x="{px + fw / 2:.1f}" y="{py + 17:.1f}" fill="{text_main}" font-size="10.5" font-weight="600" text-anchor="middle" class="font-px-mono">{sd}</text>'
                )
                px += fw + gx
        bands.append(f'  <g id="px-flow-layer-{i}">' + "".join(bp) + "</g>")
        y_cursor += bh
        if i < n - 1:
            ax = width / 2
            bands.append(
                f'<line x1="{ax:.1f}" y1="{y_cursor + 2}" x2="{ax:.1f}" y2="{y_cursor + arrow_gap - 6}" stroke="{prim}" stroke-width="1.4"{dash_cls}/>'
                f'<polygon points="{ax:.1f},{y_cursor + arrow_gap - 2} {ax - 4:.1f},{y_cursor + arrow_gap - 8} {ax + 4:.1f},{y_cursor + arrow_gap - 8}" fill="{acc}"/>'
            )
            y_cursor += arrow_gap

    height = y_cursor + 22
    header = render_pixel_block_header(title, subtitle or "LAYERS", flavor, c, width, right_tag=f"{n} {'LAYER' if n == 1 else 'LAYERS'}", y=28)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}{anim_css}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  <line x1="16" y1="46" x2="{width - 16}" y2="46" stroke="{border}" stroke-width="1" stroke-dasharray="4 3"/>
{chr(10).join(bands)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_pipeline(c, css_vars, items, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    tert = c.get("tertiary", "#FDE047")

    if not items:
        items = _default_pipeline()
    n = len(items)
    per_row = max(1, n) if n <= 5 else 4
    rows = [items[i : i + per_row] for i in range(0, n, per_row)]
    num_rows = len(rows)

    pad_x, top, node_h, row_gap = 26, 74, 84, 48
    conn_w = 48 if per_row <= 4 else 34
    node_w = max(110.0, (width - pad_x * 2 - (per_row - 1) * conn_w) / per_row)
    height = top + num_rows * node_h + (num_rows - 1) * row_gap + 28
    prefix = "flowSketch"

    header = render_sketch_block_header(title, subtitle or "pipeline", c, width, right_tag=f"{n} {'stage' if n == 1 else 'stages'}", seed=610)
    sep = render_rough_line(20, 52, width - 20, 52, stroke=border, stroke_width=1.1, jitter=0.9, double_stroke=False, seed=615, opacity=0.6)

    parts, global_idx, row_positions = [], 0, []
    for r_idx, row in enumerate(rows):
        ry = top + r_idx * (node_h + row_gap)
        row_total_w = len(row) * node_w + (len(row) - 1) * conn_w
        rx_start = (width - row_total_w) / 2.0
        cur_pos = []
        for c_idx, node in enumerate(row):
            nx = rx_start + c_idx * (node_w + conn_w)
            cur_pos.append((nx, ry, node_w, node_h, global_idx))
            is_hl = _truthy(node.get("highlight"))
            label = str(node.get("label") or node.get("title") or f"Step {global_idx + 1}")
            sub = str(node.get("sub") or node.get("subtitle") or node.get("desc") or "")
            icon_key = node.get("icon")

            hull = render_rough_rect(nx, ry, node_w, node_h, stroke=prim if is_hl else border, stroke_width=1.6 if is_hl else 1.2, fill=bg if is_hl else panel, rx=6, seed=620 + global_idx * 13, overshoot=2.0)
            star = render_rough_star(nx + node_w - 12, ry + 12, r=5.0, fill=tert, stroke=tert, seed=630 + global_idx) if is_hl else ""
            icon_svg = ""
            if icon_key:
                ix, iy = nx + node_w / 2 - 12, ry + 12
                icon_svg = (
                    render_rough_rect(ix, iy, 24, 24, stroke=border, stroke_width=0.9, fill=panel if is_hl else bg, rx=4, seed=640 + global_idx, overshoot=1.0)
                    + f'<g transform="translate({ix + 4:.1f}, {iy + 4:.1f}) scale(0.8)" color="{prim if is_hl else acc}">{get_tech_icon_svg(str(icon_key))}</g>'
                )
                ly, sy = ry + 54, ry + 70
            else:
                ly, sy = ry + (38 if sub else 46), ry + 58

            l_disp = clamp_sans_text_to_width(escape_xml(label), node_w - 18, 12.5)
            s_disp = clamp_sans_text_to_width(escape_xml(sub), node_w - 16, 10) if sub else ""
            parts.append(
                f'  <g id="sk-flow-node-{global_idx}">{hull}{star}{icon_svg}'
                f'<text x="{nx + node_w / 2:.1f}" y="{ly}" fill="{prim if is_hl else text_main}" font-size="12.5" font-weight="700" text-anchor="middle" class="font-sketch">{l_disp}</text>'
                + (f'<text x="{nx + node_w / 2:.1f}" y="{sy}" fill="{text_dim}" font-size="10" text-anchor="middle" class="font-sketch-mono">{s_disp}</text>' if s_disp else '')
                + '</g>'
            )
            if c_idx > 0:
                px1, px2, py = nx - conn_w + 4, nx - 4, ry + node_h / 2
                parts.append(render_rough_arrow(px1, py, px2, py, stroke=prim, stroke_width=1.4, arrow_size=6.5, seed=660 + global_idx))
                elbl = _edge_label_for(items, global_idx)
                if elbl:
                    ec = clamp_sans_text_to_width(escape_xml(elbl), conn_w + 26, 9.5)
                    ew = max(34, int(measure_sans_text_width(ec, 9.5) + 12))
                    emx = (px1 + px2) / 2 - ew / 2
                    parts.append(
                        render_rough_rect(emx, py - 24, ew, 16, stroke=border, stroke_width=0.9, fill=bg, rx=4, seed=680 + global_idx, overshoot=0.8)
                        + f'<text x="{(px1 + px2) / 2:.1f}" y="{py - 12.5:.1f}" fill="{text_dim}" font-size="9.5" font-weight="600" text-anchor="middle" class="font-sketch">{ec}</text>'
                    )
            global_idx += 1
        row_positions.append(cur_pos)

    for r_idx in range(num_rows - 1):
        ln, fn = row_positions[r_idx][-1], row_positions[r_idx + 1][0]
        sx, sy = ln[0] + ln[2], ln[1] + ln[3] / 2
        ex, ey = fn[0], fn[1] + fn[3] / 2
        mid_y = (ln[1] + ln[3] + fn[1]) / 2
        gr, gl = min(width - 14, sx + 14), max(14, ex - 14)
        parts.append(
            render_rough_line(sx + 2, sy, gr, sy, stroke=prim, stroke_width=1.3, double_stroke=False, seed=700 + r_idx)
            + render_rough_line(gr, sy, gr, mid_y, stroke=prim, stroke_width=1.3, double_stroke=False, seed=705 + r_idx)
            + render_rough_line(gr, mid_y, gl, mid_y, stroke=prim, stroke_width=1.3, double_stroke=False, seed=710 + r_idx)
            + render_rough_line(gl, mid_y, gl, ey, stroke=prim, stroke_width=1.3, double_stroke=False, seed=715 + r_idx)
            + render_rough_arrow(gl, ey, ex - 4, ey, stroke=prim, stroke_width=1.3, arrow_size=6.5, seed=720 + r_idx)
        )
        elbl = _edge_label_for(items, fn[4])
        if elbl:
            ec = clamp_sans_text_to_width(escape_xml(elbl), 120, 9.5)
            ew = max(40, int(measure_sans_text_width(ec, 9.5) + 14))
            parts.append(
                render_rough_rect(width / 2 - ew / 2, mid_y - 8, ew, 16, stroke=border, stroke_width=0.9, fill=bg, rx=4, seed=730 + r_idx, overshoot=0.8)
                + f'<text x="{width / 2:.1f}" y="{mid_y + 3:.1f}" fill="{text_dim}" font-size="9.5" font-weight="600" text-anchor="middle" class="font-sketch">{ec}</text>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=600)}
  {header}
  {sep}
{chr(10).join(parts)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_layers(c, css_vars, items, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    tert = c.get("tertiary", "#FDE047")

    if not items:
        items = _default_layers()
    n = len(items)
    pad_x, band_w, label_col_w, top, arrow_gap = 22, width - 44, 148, 68, 24
    prefix = "flowSketch"

    bands, y_cursor = [], top
    for i, item in enumerate(items):
        lname = str(item.get("layer") or item.get("label") or item.get("title") or f"Layer {i + 1}").upper()
        sub_items = _split_csv(item.get("items")) or [str(item.get("desc") or item.get("sub") or "—")]
        is_hl = _truthy(item.get("highlight"))
        area_x, area_w, ph, gx, gy = pad_x + label_col_w + 16, band_w - label_col_w - 30, 28, 8, 8
        prows, crow, used = [], [], 0.0
        for si in sub_items:
            sd = clamp_sans_text_to_width(escape_xml(si), area_w - 24, 11)
            pw = max(68.0, measure_sans_text_width(sd, 11) + 24)
            if crow and used + gx + pw > area_w:
                prows.append(crow)
                crow, used = [], 0.0
            crow.append((sd, pw))
            used += pw + (gx if len(crow) > 1 else 0)
        if crow:
            prows.append(crow)
        bh = max(56, 24 + len(prows) * ph + (len(prows) - 1) * gy)

        hull = render_rough_rect(pad_x, y_cursor, band_w, bh, stroke=prim if is_hl else border, stroke_width=1.5 if is_hl else 1.2, fill=panel, rx=6, seed=750 + i * 19, overshoot=2.0)
        div_l = render_rough_line(pad_x + label_col_w, y_cursor + 10, pad_x + label_col_w, y_cursor + bh - 10, stroke=border, stroke_width=1.0, double_stroke=False, seed=760 + i, opacity=0.7)
        strip = render_rough_line(pad_x + 3, y_cursor + 8, pad_x + 3, y_cursor + bh - 8, stroke=prim, stroke_width=2.8, double_stroke=False, seed=770 + i) if is_hl else ""
        star = render_rough_star(pad_x + band_w - 12, y_cursor + 12, r=4.8, fill=tert, stroke=tert, seed=775 + i) if is_hl else ""
        ln_disp = clamp_sans_text_to_width(escape_xml(lname), label_col_w - 24, 11)
        bp = [
            hull, div_l, strip, star,
            f'<text x="{pad_x + 16}" y="{y_cursor + bh / 2 + 4:.1f}" fill="{prim if is_hl else text_dim}" font-size="11" font-weight="700" class="font-sketch">{ln_disp}</text>',
        ]
        py_s = y_cursor + (bh - (len(prows) * ph + (len(prows) - 1) * gy)) / 2
        for pr_i, prow in enumerate(prows):
            py, px = py_s + pr_i * (ph + gy), area_x
            total_pw = sum(p[1] for p in prow) + gx * (len(prow) - 1)
            extra = (area_w - total_pw) / len(prow) if len(prows) == 1 and len(prow) <= 5 and total_pw < area_w else 0
            for j, (sd, pw) in enumerate(prow):
                fw = pw + extra
                bp.append(
                    render_rough_rect(px, py, fw, ph, stroke=acc if is_hl else border, stroke_width=1.0, fill=bg, rx=5, seed=780 + i * 20 + j, overshoot=1.0)
                    + f'<text x="{px + fw / 2:.1f}" y="{py + 18:.1f}" fill="{text_main}" font-size="11" font-weight="600" text-anchor="middle" class="font-sketch">{sd}</text>'
                )
                px += fw + gx
        bands.append(f'  <g id="sk-flow-layer-{i}">' + "".join(bp) + "</g>")
        y_cursor += bh
        if i < n - 1:
            ax = width / 2
            bands.append(render_rough_arrow(ax, y_cursor + 2, ax, y_cursor + arrow_gap - 3, stroke=prim, stroke_width=1.4, arrow_size=5.5, seed=820 + i))
            y_cursor += arrow_gap

    height = y_cursor + 22
    header = render_sketch_block_header(title, subtitle or "layers", c, width, right_tag=f"{n} {'layer' if n == 1 else 'layers'}", seed=740)
    sep = render_rough_line(20, 52, width - 20, 52, stroke=border, stroke_width=1.1, jitter=0.9, double_stroke=False, seed=745, opacity=0.6)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=735)}
  {header}
  {sep}
{chr(10).join(bands)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_flow(
    items: Optional[List[Dict[str, Any]]] = None,
    layout: str = "pipeline",
    title: str = "ARCHITECTURE",
    subtitle: Optional[str] = None,
    animate: Any = True,
    style=None,
    primary=None,
    accent=None,
    mode="auto",
    preset=None,
    width=850,
    tertiary=None,
    theme=None,
) -> str:
    """
    Renders a pipeline or layered architecture diagram in Modern, Pixel (3 flavors), or Sketch.
    """
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name,
        theme=theme_name,
        mode=mode,
        primary=primary,
        accent=accent,
        preset=preset,
        tertiary=tertiary,
    )

    anim = _truthy(animate, default=True)
    lay = str(layout or "pipeline").strip().lower()
    is_layers = lay in ("layer", "layers", "stack", "stacked")
    w = int(width)

    if style_name == "sketch":
        return _render_sketch_layers(c, css_vars, items, title, subtitle, w) if is_layers else _render_sketch_pipeline(c, css_vars, items, title, subtitle, w)
    if style_name != "modern":
        fl = resolve_pixel_flavor(theme_name)
        return _render_pixel_layers(fl, c, css_vars, items, title, subtitle, anim, w) if is_layers else _render_pixel_pipeline(fl, c, css_vars, items, title, subtitle, anim, w)
    return _render_layers(c, css_vars, items, title, subtitle, anim, w) if is_layers else _render_pipeline(c, css_vars, items, title, subtitle, anim, w)
