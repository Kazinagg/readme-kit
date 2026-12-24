"""
Bento feature grid component (Modern geometry).

Renders 1-4 columns of rounded feature cards with icon tiles, optional badges,
highlight styling, and span="2" bento wide cards.
"""
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    wrap_text_to_lines,
    measure_sans_text_width,
    clamp_sans_text_to_width,
    wrap_sans_text_to_lines,
)
from generator.icons import get_tech_icon_svg
from generator.components.base import (
    escape_xml,
    validate_svg,
    MODERN_BASE_STYLES,
    render_modern_defs,
    render_modern_pill,
    render_modern_block_header,
    PIXEL_BASE_STYLES,
    resolve_pixel_flavor,
    render_pixel_card,
    render_pixel_block_header,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_sketch_block_header,
    render_rough_rect,
    render_rough_star,
)


def _truthy(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val or "").strip().lower() in ("1", "true", "yes", "on")


def _default_features() -> List[Dict[str, Any]]:
    return [
        {
            "icon": "zap",
            "title": "Incremental Builds",
            "desc": "SHA-256 asset cache skips unchanged SVGs for 10-40 ms rebuilds.",
            "badge": "FAST",
        },
        {
            "icon": "shield",
            "title": "Zero Dependencies",
            "desc": "Pure Python stdlib runtime with strict XML validation on every output.",
        },
        {
            "icon": "layers",
            "title": "Adaptive Theming",
            "desc": "Automatic dark/light CSS variables tuned for native GitHub rendering.",
            "highlight": True,
        },
    ]


def _pack_rows(items: List[Dict[str, Any]], cols: int) -> List[List[Dict[str, Any]]]:
    rows: List[List[Dict[str, Any]]] = []
    curr: List[Dict[str, Any]] = []
    used = 0
    for item in items:
        try:
            span = int(item.get("span") or 1)
        except (TypeError, ValueError):
            span = 1
        span = max(1, min(span, cols))
        if used + span > cols and curr:
            rows.append(curr)
            curr = []
            used = 0
        packed = dict(item)
        packed["_col"] = used
        packed["_span"] = span
        curr.append(packed)
        used += span
    if curr:
        rows.append(curr)
    return rows


def _render_pixel_features(flavor, c, css_vars, card_list, cols, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_dim = c["text_dim"]
    title_front = c.get("title_front", prim)

    gap, pad_x = 12, 2
    usable_w = width - pad_x * 2
    unit_w = (usable_w - (cols - 1) * gap) / cols
    rows = _pack_rows(card_list, cols)
    has_header = bool(title or subtitle)
    y_cursor = 38 if has_header else 3

    cards_svg, card_idx = [], 0
    for row in rows:
        prepared, max_lines = [], 1
        for item in row:
            span = item["_span"]
            cw = unit_w * span + gap * (span - 1)
            cx = pad_x + item["_col"] * (unit_w + gap)
            raw_desc = item.get("desc") or item.get("description") or ""
            lines = wrap_text_to_lines(str(raw_desc), cw - 32, 10.5, max_lines=3)
            max_lines = max(max_lines, len(lines) if lines else 1)
            prepared.append((item, cx, cw, lines))

        row_h = max(106, 82 + max_lines * 15 + 10)
        for item, cx, cw, desc_lines in prepared:
            is_hl = _truthy(item.get("highlight"))
            icon_key = str(item.get("icon") or "sparkles")
            raw_title = str(item.get("title") or item.get("label") or f"FEATURE {card_idx + 1}").upper()
            badge = item.get("badge")

            hull = render_pixel_card(cx, y_cursor, cw, row_h, flavor, c, highlight=is_hl)
            icon_tile = (
                f'<rect x="{cx + 14:.1f}" y="{y_cursor + 14}" width="30" height="30" fill="{bg}" stroke="{prim if is_hl else border}" stroke-width="1"/>'
                f'<g transform="translate({cx + 19:.1f}, {y_cursor + 19})" color="{prim}">{get_tech_icon_svg(icon_key)}</g>'
            )
            badge_svg = ""
            if badge:
                b_txt = escape_xml(str(badge).upper())
                bw = min(cw - 60, max(46, int(measure_mono_text_width(b_txt, 9.5) + 14)))
                bx = cx + cw - bw - 12
                bcol = acc if is_hl else prim
                badge_svg = (
                    f'<rect x="{bx:.1f}" y="{y_cursor + 14}" width="{bw}" height="17" fill="{bg}" stroke="{bcol}" stroke-width="1"/>'
                    f'<text x="{bx + bw / 2:.1f}" y="{y_cursor + 26}" fill="{bcol}" font-size="9.5" font-weight="700" text-anchor="middle" class="font-px-mono">{b_txt}</text>'
                )
            t_disp = clamp_text_to_width(escape_xml(raw_title), cw - 28, 12)
            desc_svg = "".join(
                f'<text x="{cx + 14:.1f}" y="{y_cursor + 84 + li * 15}" fill="{text_dim}" font-size="10.5" class="font-px-mono">{escape_xml(ln)}</text>'
                for li, ln in enumerate(desc_lines)
            )
            cards_svg.append(
                f"""  <g id="px-feature-{card_idx}">
    {hull}
    {icon_tile}
    {badge_svg}
    <text x="{cx + 14:.1f}" y="{y_cursor + 64}" fill="{title_front}" font-size="12" font-weight="700" class="font-px-mono">{t_disp}</text>
    {desc_svg}
  </g>"""
            )
            card_idx += 1
        y_cursor += row_h + gap

    total_h = y_cursor - gap + 4
    header_svg = (
        render_pixel_block_header(title or "FEATURES", subtitle or f"{len(card_list)} CAPABILITIES", flavor, c, width, x=4, y=22)
        if has_header else ""
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
  {header_svg}
{chr(10).join(cards_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_features(c, css_vars, card_list, cols, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    tert = c.get("tertiary", "#FDE047")

    gap, pad_x = 14, 3
    usable_w = width - pad_x * 2
    unit_w = (usable_w - (cols - 1) * gap) / cols
    rows = _pack_rows(card_list, cols)
    has_header = bool(title or subtitle)
    y_cursor = 44 if has_header else 6
    prefix = "featuresSketch"

    cards_svg, card_idx = [], 0
    for row in rows:
        prepared, max_lines = [], 1
        for item in row:
            span = item["_span"]
            cw = unit_w * span + gap * (span - 1)
            cx = pad_x + item["_col"] * (unit_w + gap)
            raw_desc = item.get("desc") or item.get("description") or ""
            lines = wrap_sans_text_to_lines(str(raw_desc), cw - 36, 11.5, max_lines=3)
            max_lines = max(max_lines, len(lines) if lines else 1)
            prepared.append((item, cx, cw, lines))

        row_h = max(112, 86 + max_lines * 16 + 10)
        for item, cx, cw, desc_lines in prepared:
            is_hl = _truthy(item.get("highlight"))
            icon_key = str(item.get("icon") or "sparkles")
            raw_title = str(item.get("title") or item.get("label") or f"Feature {card_idx + 1}")
            badge = item.get("badge")

            hull = render_rough_rect(cx, y_cursor, cw, row_h, stroke=prim if is_hl else border, stroke_width=1.5 if is_hl else 1.3, fill=bg, rx=6, seed=500 + card_idx * 17, overshoot=2.5)
            tape = ""
            star = ""
            if is_hl:
                tape = f'<polygon points="{cx + cw / 2 - 22:.1f} {y_cursor - 5}, {cx + cw / 2 + 22:.1f} {y_cursor - 5}, {cx + cw / 2 + 18:.1f} {y_cursor + 7}, {cx + cw / 2 - 26:.1f} {y_cursor + 7}" fill="url(#{prefix}-tape)" stroke="{tert}" stroke-width="0.7" opacity="0.85"/>'
                star = render_rough_star(cx + cw - 16, y_cursor + row_h - 16, r=5.5, fill=tert, stroke=tert, seed=510 + card_idx)

            icon_box = render_rough_rect(cx + 16, y_cursor + 15, 32, 32, stroke=acc if is_hl else border, stroke_width=1.1, fill=panel, rx=5, seed=520 + card_idx * 3, overshoot=1.2)
            badge_svg = ""
            if badge:
                b_txt = escape_xml(str(badge))
                bw = min(cw - 64, max(48, int(measure_sans_text_width(b_txt, 10) + 18)))
                bx = cx + cw - bw - 14
                badge_svg = (
                    render_rough_rect(bx, y_cursor + 16, bw, 20, stroke=acc if is_hl else prim, stroke_width=1.0, fill=panel, rx=4, seed=540 + card_idx, overshoot=1.0)
                    + f'<text x="{bx + bw / 2:.1f}" y="{y_cursor + 30}" fill="{acc if is_hl else prim}" font-size="10" font-weight="700" text-anchor="middle" class="font-sketch">{b_txt}</text>'
                )

            t_disp = clamp_sans_text_to_width(escape_xml(raw_title), cw - 34, 13)
            desc_svg = "".join(
                f'<text x="{cx + 16:.1f}" y="{y_cursor + 88 + li * 16}" fill="{text_dim}" font-size="11.5" class="font-sketch">{escape_xml(ln)}</text>'
                for li, ln in enumerate(desc_lines)
            )
            cards_svg.append(
                f"""  <g id="sk-feature-{card_idx}">
    {hull}
    {tape}
    {icon_box}
    <g transform="translate({cx + 22:.1f}, {y_cursor + 21})" color="{prim}">{get_tech_icon_svg(icon_key)}</g>
    {badge_svg}
    <text x="{cx + 16:.1f}" y="{y_cursor + 68}" fill="{prim if is_hl else text_main}" font-size="13" font-weight="700" class="font-sketch">{t_disp}</text>
    {desc_svg}
    {star}
  </g>"""
            )
            card_idx += 1
        y_cursor += row_h + gap

    total_h = y_cursor - gap + 8
    header_svg = (
        render_sketch_block_header(title or "FEATURES", subtitle or f"{len(card_list)} capabilities", c, width, x=8, y=26, seed=490)
        if has_header else ""
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {header_svg}
{chr(10).join(cards_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_features(
    items: Optional[List[Dict[str, Any]]] = None,
    columns: int = 3,
    title: Optional[str] = None,
    subtitle: Optional[str] = None,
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
    Renders a bento-style feature card grid in Modern, Pixel (3 flavors), or Sketch.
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

    width = int(width)
    card_list = list(items) if items else _default_features()
    try:
        cols = max(1, min(int(columns), 4))
    except (TypeError, ValueError):
        cols = 3

    if style_name == "sketch":
        return _render_sketch_features(c, css_vars, card_list, cols, title, subtitle, width)
    if style_name != "modern":
        return _render_pixel_features(resolve_pixel_flavor(theme_name), c, css_vars, card_list, cols, title, subtitle, width)

    prim = c["primary"]
    acc = c["accent"]
    bg = c["bg"]
    panel = c["panel"]
    border = c["border"]
    text_main = c["text_main"]
    text_dim = c["text_dim"]

    width = int(width)
    card_list = list(items) if items else _default_features()
    try:
        cols = max(1, min(int(columns), 4))
    except (TypeError, ValueError):
        cols = 3

    gap = 14
    pad_x = 2
    usable_w = width - pad_x * 2
    unit_w = (usable_w - (cols - 1) * gap) / cols

    rows = _pack_rows(card_list, cols)
    has_header = bool(title or subtitle)
    y_cursor = 46 if has_header else 3

    prefix = "modern-features"
    cards_svg: List[str] = []

    card_idx = 0
    for row in rows:
        # Compute wrapped lines for each card to determine row height
        prepared = []
        max_lines = 1
        for item in row:
            span = item["_span"]
            cw = unit_w * span + gap * (span - 1)
            cx = pad_x + item["_col"] * (unit_w + gap)
            raw_desc = item.get("desc") or item.get("description") or ""
            lines = wrap_sans_text_to_lines(str(raw_desc), cw - 36, 11, max_lines=3)
            max_lines = max(max_lines, len(lines) if lines else 1)
            prepared.append((item, cx, cw, lines))

        row_h = 84 + max_lines * 16 + 10
        row_h = max(108, row_h)

        for item, cx, cw, desc_lines in prepared:
            is_hl = _truthy(item.get("highlight"))
            icon_key = str(item.get("icon") or "sparkles")
            raw_title = str(item.get("title") or item.get("label") or f"Feature {card_idx + 1}")
            badge = item.get("badge")

            stroke_attr = f'url(#{prefix}-border-grad)' if is_hl else border
            stroke_w = "1.4" if is_hl else "1.2"
            accent_bar = ""
            if is_hl:
                accent_bar = (
                    f'<path d="M {cx + 14:.1f} {y_cursor} L {cx + cw - 14:.1f} {y_cursor}" '
                    f'stroke="url(#{prefix}-accent-grad)" stroke-width="2" stroke-linecap="round"/>'
                )

            icon_svg = get_tech_icon_svg(icon_key)
            icon_tile = (
                f'<rect x="{cx + 18:.1f}" y="{y_cursor + 16}" width="32" height="32" rx="8" '
                f'fill="{panel}" stroke="{border}" stroke-width="0.9"/>'
                f'<g transform="translate({cx + 24:.1f}, {y_cursor + 22})" color="{prim}">{icon_svg}</g>'
            )

            badge_markup = ""
            if badge:
                b_text = escape_xml(str(badge).upper())
                badge_markup, _ = render_modern_pill(
                    cx + cw - 16,
                    y_cursor + 20,
                    b_text,
                    acc if is_hl else prim,
                    panel,
                    font_size=9.5,
                    height=20,
                    weight=700,
                    anchor_right=True,
                )

            t_disp = clamp_sans_text_to_width(escape_xml(raw_title), cw - 36, 13)
            title_svg = (
                f'<text x="{cx + 18:.1f}" y="{y_cursor + 68}" fill="{text_main}" '
                f'font-size="13" font-weight="700" class="font-sans">{t_disp}</text>'
            )

            desc_svg_parts = []
            for li, ln in enumerate(desc_lines):
                dy = y_cursor + 88 + li * 16
                desc_svg_parts.append(
                    f'<text x="{cx + 18:.1f}" y="{dy}" fill="{text_dim}" font-size="11" class="font-sans">{escape_xml(ln)}</text>'
                )

            cards_svg.append(
                f"""  <g id="feature-card-{card_idx}">
    <rect x="{cx:.1f}" y="{y_cursor}" width="{cw:.1f}" height="{row_h}" rx="12" fill="{bg}" stroke="{stroke_attr}" stroke-width="{stroke_w}"/>
    {accent_bar}
    {icon_tile}
    {badge_markup}
    {title_svg}
    {"".join(desc_svg_parts)}
  </g>"""
            )
            card_idx += 1

        y_cursor += row_h + gap

    total_h = y_cursor - gap + 4

    header_svg = ""
    if has_header:
        header_svg = render_modern_block_header(
            title or "FEATURES",
            subtitle or f"{len(card_list)} capabilities",
            c,
            x=6,
            y=8,
            max_width=width - 20,
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%">
  <defs>
{render_modern_defs(c, prefix)}
    <style>
      {css_vars}
{MODERN_BASE_STYLES}
    </style>
  </defs>
  {header_svg}
{chr(10).join(cards_svg)}
</svg>"""
    validate_svg(svg)
    return svg
