"""
Navigation bar & i18n switcher component (Modern, Pixel, Sketch).

Supports:
  * Single composite bar SVG (`generate_navbar`)
  * Individual clickable pill/button SVGs (`generate_navbar_item`) emitted inside <a href> by compiler
  * Both anchor links (`type="links"`) and language switcher (`type="i18n"`) with active `*` marker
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
from generator.icons import get_tech_icon_svg
from generator.components.base import (
    escape_xml,
    validate_svg,
    MODERN_BASE_STYLES,
    render_modern_defs,
    PIXEL_BASE_STYLES,
    resolve_pixel_flavor,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_rough_rect,
    render_rough_line,
)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", str(text or "").strip().lower()).strip("-")
    return slug or "section"


def _default_navbar_items(nav_type: str = "links") -> List[Dict[str, Any]]:
    if str(nav_type or "").lower() == "i18n":
        return [
            {"label": "EN", "href": "README.md", "active": True},
            {"label": "RU", "href": "README.ru.md", "active": False},
            {"label": "中文", "href": "README.zh.md", "active": False},
        ]
    return [
        {"label": "Overview", "href": "#overview", "active": False},
        {"label": "Install", "href": "#install", "active": False},
        {"label": "Docs", "href": "#docs", "active": False},
        {"label": "FAQ", "href": "#faq", "active": False},
    ]


def parse_navbar_items(raw: Any, nav_type: str = "links") -> List[Dict[str, Any]]:
    """
    Parses navbar entries from CSV string or list of dicts.
    Splits each item on the FIRST ':' only so 'https://...' URLs stay intact.
    Leading or trailing '*' on label marks the item as active.
    """
    if raw is None or raw == "":
        return _default_navbar_items(nav_type)

    parsed: List[Dict[str, Any]] = []
    if isinstance(raw, (list, tuple)):
        for it in raw:
            if isinstance(it, dict):
                lbl = str(it.get("label") or it.get("name") or it.get("text") or "").strip()
                if not lbl:
                    continue
                active = bool(it.get("active", False))
                if lbl.startswith("*") or lbl.endswith("*"):
                    active = True
                    lbl = lbl.strip("*").strip()
                href = str(it.get("href") or it.get("url") or f"#{_slugify(lbl)}").strip()
                parsed.append({"label": lbl, "href": href, "active": active})
            elif isinstance(it, str):
                parsed.extend(parse_navbar_items(it, nav_type=nav_type))
    elif isinstance(raw, str):
        for chunk in raw.split(","):
            chunk = chunk.strip()
            if not chunk:
                continue
            if ":" in chunk:
                lbl, href = chunk.split(":", 1)
                lbl = lbl.strip()
                href = href.strip()
            else:
                lbl = chunk
                href = ""
            active = False
            if lbl.startswith("*") or lbl.endswith("*"):
                active = True
                lbl = lbl.strip("*").strip()
            if not lbl:
                continue
            if not href:
                href = f"#{_slugify(lbl)}"
            parsed.append({"label": lbl, "href": href, "active": active})

    return parsed if parsed else _default_navbar_items(nav_type)


def _measure_item_width(label: str, style_name: str, is_i18n: bool, active: bool) -> int:
    disp = str(label or "").strip()
    if style_name == "pixel":
        w = int(measure_mono_text_width(f"[ {disp.upper()} ]", 10.5) + 18)
        return max(52, min(w, 260))
    if style_name == "sketch":
        w = int(measure_sans_text_width(disp, 11.5) + 28 + (8 if active else 0))
        return max(48, min(w, 260))
    w = int(measure_sans_text_width(disp, 11.0) + 28 + (10 if is_i18n and active else 0))
    return max(48, min(w, 260))


def _render_item_inner(label, active, nav_type, style_name, flavor, c, w, h, seed=10):
    prim, acc = c["primary"], c["accent"]
    panel, border = c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    is_i18n = str(nav_type or "").lower() == "i18n"

    if style_name == "modern":
        disp = clamp_sans_text_to_width(escape_xml(str(label).strip()), max(24.0, w - 20), 11.0)
        rx = h / 2.0
        ty = round(h / 2.0 + 3.8, 1)
        if active:
            fill_bg = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx - 1:.1f}" fill="{prim}" fill-opacity="0.16" stroke="{prim}" stroke-width="1.2"/>'
            tcol = prim
            fw = "700"
        else:
            fill_bg = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx - 1:.1f}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            tcol = text_main
            fw = "500"
        dot = ""
        tx = w / 2.0
        if active and is_i18n:
            dot = f'<circle cx="12" cy="{h / 2.0:.1f}" r="2.8" fill="{prim}"/>'
            tx = w / 2.0 + 4.5
        return (
            f'{fill_bg}{dot}'
            f'<text x="{tx:.1f}" y="{ty}" fill="{tcol}" font-size="11" font-weight="{fw}" text-anchor="middle" class="font-sans">{disp}</text>'
        )

    if style_name == "sketch":
        disp = clamp_sans_text_to_width(escape_xml(str(label).strip()), max(24.0, w - 20), 11.5)
        ty = round(h / 2.0 + 4.0, 1)
        stroke_col = prim if active else border
        fill_col = prim if active else panel
        fill_op = 0.18 if active else 0.75
        box = render_rough_rect(1, 2, w - 2, h - 4, stroke=stroke_col, stroke_width=1.4 if active else 1.1, fill=fill_col, fill_opacity=fill_op, rx=5, jitter=0.8, overshoot=1.6, seed=seed)
        ul = ""
        if active:
            ul = render_rough_line(10, h - 5, w - 10, h - 5, stroke=prim, stroke_width=1.6, jitter=0.5, double_stroke=False, seed=seed + 7)
        tcol = prim if active else text_main
        return (
            f'{box}{ul}'
            f'<text x="{w / 2.0:.1f}" y="{ty}" fill="{tcol}" font-size="11.5" font-weight="{"700" if active else "600"}" text-anchor="middle" class="font-sketch">{disp}</text>'
        )

    # Pixel (cyberpunk / tactical / minimal)
    txt = f"[ {str(label).strip().upper()} ]"
    disp = clamp_text_to_width(escape_xml(txt), max(24.0, w - 10), 10.5)
    ty = round(h / 2.0 + 3.6, 1)
    if flavor == "tactical":
        ch = 5
        pts = f"{ch},1 {w - 1},1 {w - 1},{h - ch} {w - ch},{h - 1} 1,{h - 1} 1,{ch}"
        if active:
            hull = f'<polygon points="{pts}" fill="{prim}" fill-opacity="0.18" stroke="{prim}" stroke-width="1.3"/>'
        else:
            hull = f'<polygon points="{pts}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
    elif flavor == "minimal":
        if active:
            hull = (
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{prim}" stroke-width="1"/>'
                f'<line x1="1" y1="{h - 1}" x2="{w - 1}" y2="{h - 1}" stroke="{prim}" stroke-width="2"/>'
            )
        else:
            hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
    else:
        if active:
            hull = (
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{prim}" fill-opacity="0.16" stroke="{prim}" stroke-width="1.2"/>'
                f'<rect x="1" y="1" width="3" height="3" fill="{prim}"/>'
                f'<rect x="{w - 4}" y="{h - 4}" width="3" height="3" fill="{acc}"/>'
            )
        else:
            hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="{panel}" stroke="{border}" stroke-width="1"/>'

    tcol = prim if active else text_dim
    return f'{hull}<text x="{w / 2.0:.1f}" y="{ty}" fill="{tcol}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">{disp}</text>'


def generate_navbar_item(
    label: str,
    active: bool = False,
    nav_type: str = "links",
    height: int = 30,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a single compact clickable navbar button SVG (exact px width/height)."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    flavor = resolve_pixel_flavor(theme_name)
    is_i18n = str(nav_type or "").lower() == "i18n"
    h = max(24, int(height or 30))
    w = _measure_item_width(label, style_name, is_i18n, bool(active))
    inner = _render_item_inner(label, bool(active), nav_type, style_name, flavor, c, w, h, seed=510)

    if style_name == "modern":
        extra_css = MODERN_BASE_STYLES
        extra_defs = render_modern_defs(c, "nav-item")
        sr = ""
    elif style_name == "sketch":
        extra_css = SKETCH_BASE_STYLES
        extra_defs = render_sketch_defs(c, "nav-item-sk")
        sr = ""
    else:
        extra_css = PIXEL_BASE_STYLES
        extra_defs = ""
        sr = ' shape-rendering="crispEdges"'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"{sr}>
  <defs>
    <style>
      {css_vars}
{extra_css}
    </style>
{extra_defs}
  </defs>
  {inner}
</svg>"""
    validate_svg(svg)
    return svg


def generate_navbar(
    items=None,
    nav_type: str = "links",
    title: Optional[str] = None,
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a full-width centered navigation / i18n bar SVG with clean row wrapping."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    flavor = resolve_pixel_flavor(theme_name)
    is_i18n = str(nav_type or "").lower() == "i18n"
    try:
        w = max(320, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    nav_items = parse_navbar_items(items, nav_type=nav_type)
    item_h = 30
    sep_w = 20 if style_name == "pixel" else 16
    row_gap = 10
    pad_x = 20
    max_row_w = w - pad_x * 2 - (26 if is_i18n else 0)

    # Pack into rows
    rows: List[List[Dict[str, Any]]] = []
    cur_row: List[Dict[str, Any]] = []
    cur_w = 0
    for it in nav_items:
        iw = _measure_item_width(it["label"], style_name, is_i18n, it["active"])
        entry = dict(it, w=iw)
        needed = iw if not cur_row else sep_w + iw
        if cur_row and cur_w + needed > max_row_w:
            rows.append(cur_row)
            cur_row = [entry]
            cur_w = iw
        else:
            cur_row.append(entry)
            cur_w += needed
    if cur_row:
        rows.append(cur_row)

    top_pad = 12
    total_h = top_pad * 2 + len(rows) * item_h + (len(rows) - 1) * row_gap
    prim, bg, border, text_dim = c["primary"], c["bg"], c["border"], c["text_dim"]
    globe_svg = get_tech_icon_svg("globe") if is_i18n else ""

    row_parts = []
    for ri, row in enumerate(rows):
        row_total = sum(x["w"] for x in row) + sep_w * max(0, len(row) - 1)
        if is_i18n and ri == 0:
            row_total += 24
        sx = max(float(pad_x), (w - row_total) / 2.0)
        ry = top_pad + ri * (item_h + row_gap)
        if is_i18n and ri == 0:
            row_parts.append(f'<g transform="translate({sx:.1f}, {ry + 6:.1f}) scale(0.9)" color="{text_dim}">{globe_svg}</g>')
            sx += 24
        for idx, it in enumerate(row):
            inner = _render_item_inner(it["label"], it["active"], nav_type, style_name, flavor, c, it["w"], item_h, seed=530 + ri * 20 + idx * 5)
            row_parts.append(f'<g transform="translate({sx:.1f}, {ry:.1f})">{inner}</g>')
            sx += it["w"]
            if idx < len(row) - 1:
                sep_cx = sx + sep_w / 2.0
                sep_cy = ry + item_h / 2.0 + 3.5
                if style_name == "pixel":
                    row_parts.append(f'<text x="{sep_cx:.1f}" y="{sep_cy:.1f}" fill="{prim}" font-size="10" text-anchor="middle" class="font-px-mono">//</text>')
                elif style_name == "sketch":
                    row_parts.append(f'<text x="{sep_cx:.1f}" y="{sep_cy:.1f}" fill="{text_dim}" font-size="13" text-anchor="middle" class="font-sketch">~</text>')
                else:
                    row_parts.append(f'<circle cx="{sep_cx:.1f}" cy="{ry + item_h / 2.0:.1f}" r="1.8" fill="{border}"/>')
                sx += sep_w

    if style_name == "modern":
        extra_css = MODERN_BASE_STYLES
        extra_defs = render_modern_defs(c, "navbar-mod")
        hull = f'<rect x="1" y="1" width="{w - 2}" height="{total_h - 2}" rx="12" fill="{bg}" stroke="{border}" stroke-width="1"/>'
        sr = ""
    elif style_name == "sketch":
        extra_css = SKETCH_BASE_STYLES
        extra_defs = render_sketch_defs(c, "navbar-sk")
        hull = render_rough_rect(2, 2, w - 4, total_h - 4, stroke=border, stroke_width=1.2, fill=bg, rx=8, seed=500, overshoot=2.0)
        sr = ""
    else:
        extra_css = PIXEL_BASE_STYLES
        extra_defs = ""
        hull = (
            f'<rect x="1" y="1" width="{w - 2}" height="{total_h - 2}" fill="{bg}" stroke="{border}" stroke-width="1"/>'
            f'<rect x="1" y="1" width="5" height="5" fill="{prim}"/>'
            f'<rect x="{w - 6}" y="{total_h - 6}" width="5" height="5" fill="{prim}"/>'
        )
        sr = ' shape-rendering="crispEdges"'

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {total_h}" width="100%" height="100%"{sr}>
  <defs>
    <style>
      {css_vars}
{extra_css}
    </style>
{extra_defs}
  </defs>
  {hull}
  {"".join(row_parts)}
</svg>"""
    validate_svg(svg)
    return svg
