"""
Screenshot / demo mockup frame component (Modern, Pixel, Sketch).

GitHub Camo compatibility:
  External images cannot be loaded inside <svg>. In Markdown templates, the compiler emits:
    * browser / terminal: SVG `part="top"` cap + HTML table around real <img>/content + SVG `part="bottom"` cap
    * before-after: SVG `part="ba-header"` + 2-column HTML table + optional SVG `part="bottom"` cap
  For CLI, MCP, Studio preview, and Gallery, `part="full"` produces a self-contained vector showcase SVG.
"""
from typing import Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    clamp_text_to_width,
    clamp_sans_text_to_width,
)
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


def _render_top_content(style_name, flavor, c, w, h, mtype, url_or_title):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    prefix = "CRT" if mtype == "browser" else "TERM"

    if style_name == "modern":
        label = clamp_sans_text_to_width(escape_xml(url_or_title), max(80.0, w - 260), 11)
        pill_w = min(w - 200, max(200, int(w * 0.56)))
        pill_x = (w - pill_w) / 2.0
        return (
            f'<path d="M 1 13 Q 1 1 13 1 L {w - 13} 1 Q {w - 1} 1 {w - 1} 13 L {w - 1} {h} L 1 {h} Z" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<circle cx="22" cy="{h / 2.0:.1f}" r="5" fill="#FF5F56"/>'
            f'<circle cx="38" cy="{h / 2.0:.1f}" r="5" fill="#FFBD2E"/>'
            f'<circle cx="54" cy="{h / 2.0:.1f}" r="5" fill="#27C93F"/>'
            f'<rect x="{pill_x:.1f}" y="9" width="{pill_w}" height="{h - 18}" rx="12" fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
            f'<text x="{w / 2.0:.1f}" y="{h / 2.0 + 3.8:.1f}" fill="{text_dim}" font-size="11" text-anchor="middle" class="font-mono">{label}</text>'
            f'<line x1="1" y1="{h - 0.5:.1f}" x2="{w - 1}" y2="{h - 0.5:.1f}" stroke="{border}" stroke-width="1"/>'
        )

    if style_name == "sketch":
        label = clamp_sans_text_to_width(escape_xml(url_or_title), max(80.0, w - 240), 11.5)
        frame = render_rough_rect(2, 6, w - 4, h - 7, stroke=border, stroke_width=1.3, fill=panel, rx=4, seed=960, overshoot=2.0)
        pill_w = min(w - 220, max(200, int(w * 0.52)))
        pill_x = (w - pill_w) / 2.0
        pill = render_rough_rect(pill_x, 12, pill_w, h - 18, stroke=border, stroke_width=0.9, fill=bg, rx=6, seed=962, overshoot=1.2)
        tert = c.get("tertiary", "#FDE047")
        tape_l = f'<polygon points="10,2 64,0 58,14 4,16" fill="url(#mockup-sk-tape)" stroke="{tert}" stroke-width="0.8" fill-opacity="0.85"/>'
        tape_r = f'<polygon points="{w - 64},0 {w - 10},2 {w - 4},16 {w - 58},14" fill="url(#mockup-sk-tape)" stroke="{tert}" stroke-width="0.8" fill-opacity="0.85"/>'
        return (
            f'{frame}{pill}{tape_l}{tape_r}'
            f'<text x="{w / 2.0:.1f}" y="{h / 2.0 + 6:.1f}" fill="{text_main}" font-size="11.5" text-anchor="middle" class="font-sketch">{label}</text>'
        )

    # Pixel (cyberpunk / tactical / minimal)
    disp = clamp_text_to_width(escape_xml(f"{prefix} // {url_or_title}"), max(80.0, w - 180), 10.5)
    if flavor == "tactical":
        ch = 8
        hull = f'<polygon points="{ch},1 {w - ch},1 {w - 1},{ch} {w - 1},{h} 1,{h} 1,{ch}" fill="{panel}" stroke="{border}" stroke-width="1.2"/>'
        acc_bar = f'<polygon points="1,1 14,1 1,14" fill="{prim}"/>'
    elif flavor == "minimal":
        hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 1}" fill="{panel}" stroke="{border}" stroke-width="1"/><line x1="1" y1="1" x2="{w - 1}" y2="1" stroke="{prim}" stroke-width="2"/>'
        acc_bar = ""
    else:
        hull = f'<rect x="1" y="1" width="{w - 2}" height="{h - 1}" fill="{panel}" stroke="{border}" stroke-width="1.2"/><rect x="1" y="1" width="6" height="6" fill="{prim}"/><rect x="{w - 7}" y="1" width="6" height="6" fill="{acc}"/>'
        acc_bar = ""
    return (
        f'{hull}{acc_bar}'
        f'<rect x="18" y="{h // 2 - 4}" width="8" height="8" fill="{prim}"/>'
        f'<rect x="30" y="{h // 2 - 4}" width="8" height="8" fill="{acc}"/>'
        f'<text x="50" y="{h // 2 + 4}" fill="{text_main}" font-size="10.5" font-weight="700" class="font-px-mono">{disp}</text>'
        f'<rect x="{w - 58}" y="{h // 2 - 7}" width="42" height="14" fill="{bg}" stroke="{prim}" stroke-width="1"/>'
        f'<text x="{w - 37}" y="{h // 2 + 3.5:.1f}" fill="{prim}" font-size="8.5" font-weight="700" text-anchor="middle" class="font-px-mono">LIVE</text>'
    )


def _render_bottom_content(style_name, flavor, c, w, h, caption):
    prim, acc = c["primary"], c["accent"]
    panel, border = c["panel"], c["border"]
    text_dim = c["text_dim"]
    cap = caption or "READY"

    if style_name == "modern":
        disp = clamp_sans_text_to_width(escape_xml(cap), max(80.0, w - 48), 11)
        return (
            f'<path d="M 1 0 L {w - 1} 0 L {w - 1} {h - 12} Q {w - 1} {h - 1} {w - 12} {h - 1} L 12 {h - 1} Q 1 {h - 1} 1 {h - 12} Z" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{w / 2.0:.1f}" y="{h / 2.0 + 3.8:.1f}" fill="{text_dim}" font-size="11" text-anchor="middle" class="font-sans">{disp}</text>'
        )

    if style_name == "sketch":
        disp = clamp_sans_text_to_width(escape_xml(cap), max(80.0, w - 48), 12.5)
        frame = render_rough_rect(2, 0, w - 4, h - 3, stroke=border, stroke_width=1.3, fill=panel, rx=4, seed=970, overshoot=1.8)
        return f'{frame}<text x="{w / 2.0:.1f}" y="{h / 2.0 + 4.5:.1f}" fill="{text_dim}" font-size="12.5" text-anchor="middle" class="font-sketch">{disp}</text>'

    disp = clamp_text_to_width(escape_xml(f"// {cap.upper()}"), max(80.0, w - 48), 9.5)
    if flavor == "tactical":
        ch = 7
        hull = f'<polygon points="1,0 {w - 1},0 {w - 1},{h - ch} {w - ch},{h - 1} {ch},{h - 1} 1,{h - ch}" fill="{panel}" stroke="{border}" stroke-width="1.2"/>'
    else:
        hull = f'<rect x="1" y="0" width="{w - 2}" height="{h - 1}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
    return (
        f'{hull}'
        f'<text x="16" y="{h / 2.0 + 3.5:.1f}" fill="{prim}" font-size="9.5" class="font-px-mono">{disp}</text>'
        f'<rect x="{w - 24}" y="{h / 2.0 - 2:.1f}" width="10" height="4" fill="{acc}"/>'
    )


def _render_ba_header_content(style_name, flavor, c, w, h, before_label, after_label):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_dim = c["text_dim"]
    half = w / 2.0
    bl = escape_xml(str(before_label or "BEFORE").upper())
    al = escape_xml(str(after_label or "AFTER").upper())

    if style_name == "modern":
        bl_d = clamp_sans_text_to_width(bl, half - 80, 11)
        al_d = clamp_sans_text_to_width(al, half - 80, 11)
        return (
            f'<path d="M 1 12 Q 1 1 12 1 L {w - 12} 1 Q {w - 1} 1 {w - 1} 12 L {w - 1} {h} L 1 {h} Z" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<line x1="{half:.1f}" y1="6" x2="{half:.1f}" y2="{h - 6}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{text_dim}" font-size="11" font-weight="700" text-anchor="middle" class="font-sans">{bl_d}</text>'
            f'<text x="{half + half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="font-sans">{al_d}</text>'
            f'<circle cx="{half:.1f}" cy="{h / 2.0:.1f}" r="11" fill="{bg}" stroke="{prim}" stroke-width="1"/>'
            f'<text x="{half:.1f}" y="{h / 2.0 + 3.5:.1f}" fill="{prim}" font-size="9" font-weight="700" text-anchor="middle" class="font-mono">→</text>'
        )

    if style_name == "sketch":
        bl_d = clamp_sans_text_to_width(bl, half - 80, 12)
        al_d = clamp_sans_text_to_width(al, half - 80, 12)
        frame = render_rough_rect(2, 2, w - 4, h - 3, stroke=border, stroke_width=1.2, fill=panel, rx=4, seed=980, overshoot=1.8)
        mid_line = render_rough_line(half, 3, half, h - 1, stroke=border, stroke_width=1.0, jitter=0.5, double_stroke=False, seed=982)
        return (
            f'{frame}{mid_line}'
            f'<text x="{half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{text_dim}" font-size="12" font-weight="700" text-anchor="middle" class="font-sketch">{bl_d}</text>'
            f'<text x="{half + half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{prim}" font-size="12" font-weight="700" text-anchor="middle" class="font-sketch">{al_d}</text>'
        )

    bl_d = clamp_text_to_width(f"[ {bl} ]", half - 80, 10.5)
    al_d = clamp_text_to_width(f"[ {al} ]", half - 80, 10.5)
    return (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 1}" fill="{panel}" stroke="{border}" stroke-width="1.2"/>'
        f'<line x1="{half:.1f}" y1="1" x2="{half:.1f}" y2="{h}" stroke="{border}" stroke-width="1"/>'
        f'<text x="{half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{text_dim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">{bl_d}</text>'
        f'<text x="{half + half / 2.0:.1f}" y="{h / 2.0 + 4:.1f}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">{al_d}</text>'
        f'<rect x="{half - 14:.1f}" y="{h / 2.0 - 8:.1f}" width="28" height="16" fill="{bg}" stroke="{acc}" stroke-width="1"/>'
        f'<text x="{half:.1f}" y="{h / 2.0 + 3.5:.1f}" fill="{acc}" font-size="9" font-weight="700" text-anchor="middle" class="font-px-mono">VS</text>'
    )


def _render_canvas_preview(style_name, c, w, y0, ch, mtype, before_label, after_label):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    font_cls = "font-px-mono" if style_name == "pixel" else ("font-sketch" if style_name == "sketch" else "font-sans")
    rx = 0 if style_name == "pixel" else 8

    if mtype == "terminal":
        lines = [
            ("$ readme-kit compile README.template.md", prim),
            ("  → parsed 29 component types across 5 themes", text_dim),
            ("  → validated 145 adaptive SVG assets (0 errors)", text_main),
            ("[OK] Compiled README.md in 0.06s", c.get("success", prim)),
        ]
        body = [f'<rect x="1" y="{y0}" width="{w - 2}" height="{ch}" fill="{bg}" stroke="{border}" stroke-width="1"/>']
        for i, (ln, col) in enumerate(lines):
            body.append(f'<text x="26" y="{y0 + 40 + i * 28}" fill="{col}" font-size="12" class="font-mono">{escape_xml(ln)}</text>')
        return "".join(body)

    if mtype == "before-after":
        half = w / 2.0
        return (
            f'<rect x="1" y="{y0}" width="{w - 2}" height="{ch}" fill="{bg}" stroke="{border}" stroke-width="1"/>'
            f'<line x1="{half:.1f}" y1="{y0}" x2="{half:.1f}" y2="{y0 + ch}" stroke="{border}" stroke-width="1.2" stroke-dasharray="5 4"/>'
            f'<rect x="28" y="{y0 + 26}" width="{half - 56:.1f}" height="{ch - 52}" rx="{rx}" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<rect x="44" y="{y0 + 46}" width="{half * 0.45:.1f}" height="10" rx="{rx}" fill="{border}"/>'
            f'<rect x="44" y="{y0 + 68}" width="{half * 0.62:.1f}" height="8" rx="{rx}" fill="{border}" fill-opacity="0.55"/>'
            f'<rect x="44" y="{y0 + 86}" width="{half * 0.50:.1f}" height="8" rx="{rx}" fill="{border}" fill-opacity="0.4"/>'
            f'<text x="{half / 2.0:.1f}" y="{y0 + ch - 38}" fill="{text_dim}" font-size="11" text-anchor="middle" class="{font_cls}">{escape_xml(before_label)}</text>'
            f'<rect x="{half + 28:.1f}" y="{y0 + 26}" width="{half - 56:.1f}" height="{ch - 52}" rx="{rx}" fill="{panel}" stroke="{prim}" stroke-width="1.2"/>'
            f'<rect x="{half + 44:.1f}" y="{y0 + 46}" width="{half * 0.48:.1f}" height="10" rx="{rx}" fill="{prim}"/>'
            f'<rect x="{half + 44:.1f}" y="{y0 + 68}" width="{half * 0.66:.1f}" height="8" rx="{rx}" fill="{acc}" fill-opacity="0.7"/>'
            f'<rect x="{half + 44:.1f}" y="{y0 + 86}" width="{half * 0.56:.1f}" height="8" rx="{rx}" fill="{prim}" fill-opacity="0.45"/>'
            f'<text x="{half + half / 2.0:.1f}" y="{y0 + ch - 38}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="{font_cls}">{escape_xml(after_label)}</text>'
        )

    # Browser stylized UI wireframe canvas
    side_w = 170
    main_x = side_w + 34
    main_w = w - main_x - 24
    return (
        f'<rect x="1" y="{y0}" width="{w - 2}" height="{ch}" fill="{bg}" stroke="{border}" stroke-width="1"/>'
        f'<rect x="18" y="{y0 + 18}" width="{side_w}" height="{ch - 36}" rx="{rx}" fill="{panel}" stroke="{border}" stroke-width="0.9"/>'
        f'<rect x="34" y="{y0 + 36}" width="92" height="10" rx="{rx}" fill="{prim}" fill-opacity="0.8"/>'
        f'<rect x="34" y="{y0 + 60}" width="120" height="8" rx="{rx}" fill="{border}"/>'
        f'<rect x="34" y="{y0 + 78}" width="106" height="8" rx="{rx}" fill="{border}" fill-opacity="0.7"/>'
        f'<rect x="34" y="{y0 + 96}" width="114" height="8" rx="{rx}" fill="{border}" fill-opacity="0.5"/>'
        f'<rect x="{main_x}" y="{y0 + 18}" width="{main_w}" height="68" rx="{rx}" fill="{panel}" stroke="{prim}" stroke-opacity="0.6" stroke-width="1"/>'
        f'<rect x="{main_x + 18}" y="{y0 + 36}" width="{min(260, main_w * 0.48):.1f}" height="12" rx="{rx}" fill="{prim}"/>'
        f'<rect x="{main_x + 18}" y="{y0 + 58}" width="{min(360, main_w * 0.65):.1f}" height="8" rx="{rx}" fill="{text_dim}" fill-opacity="0.5"/>'
        f'<rect x="{main_x}" y="{y0 + 100}" width="{(main_w - 16) / 2.0:.1f}" height="{ch - 118}" rx="{rx}" fill="{panel}" stroke="{border}" stroke-width="0.9"/>'
        f'<rect x="{main_x + (main_w + 16) / 2.0:.1f}" y="{y0 + 100}" width="{(main_w - 16) / 2.0:.1f}" height="{ch - 118}" rx="{rx}" fill="{panel}" stroke="{border}" stroke-width="0.9"/>'
        f'<rect x="{main_x + 18}" y="{y0 + 118}" width="64" height="10" rx="{rx}" fill="{acc}"/>'
        f'<rect x="{main_x + (main_w + 16) / 2.0 + 18:.1f}" y="{y0 + 118}" width="64" height="10" rx="{rx}" fill="{prim}"/>'
    )


def generate_mockup(
    mockup_type: str = "browser",
    url: str = "https://app.example.com",
    title: Optional[str] = None,
    caption: str = "",
    before_label: str = "BEFORE",
    after_label: str = "AFTER",
    part: str = "full",
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a browser, terminal, or before/after mockup frame SVG (full or bezel cap parts)."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    flavor = resolve_pixel_flavor(theme_name)
    try:
        w = max(360, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    mtype = str(mockup_type or "browser").strip().lower().replace("_", "-")
    if mtype not in ("browser", "terminal", "before-after"):
        mtype = "browser"
    p = str(part or "full").strip().lower().replace("_", "-")
    label_top = title if title else (url if mtype == "browser" else "readme-kit // shell")

    if style_name == "modern":
        extra_css = MODERN_BASE_STYLES
        extra_defs = render_modern_defs(c, "mockup-mod")
        sr = ""
    elif style_name == "sketch":
        extra_css = SKETCH_BASE_STYLES
        extra_defs = render_sketch_defs(c, "mockup-sk")
        sr = ""
    else:
        extra_css = PIXEL_BASE_STYLES
        extra_defs = ""
        sr = ' shape-rendering="crispEdges"'

    if p == "top":
        h = 46 if style_name == "sketch" else 42
        inner = _render_top_content(style_name, flavor, c, w, h, mtype, label_top)
    elif p == "bottom":
        h = 38 if style_name == "sketch" else 34
        inner = _render_bottom_content(style_name, flavor, c, w, h, caption)
    elif p == "ba-header":
        h = 38 if style_name == "sketch" else 36
        inner = _render_ba_header_content(style_name, flavor, c, w, h, before_label, after_label)
    else:
        top_h = 46 if style_name == "sketch" else 42
        canvas_h = 186
        bot_h = 38 if style_name == "sketch" else 34
        h = top_h + canvas_h + bot_h
        if mtype == "before-after":
            top_svg = _render_ba_header_content(style_name, flavor, c, w, top_h, before_label, after_label)
        else:
            top_svg = _render_top_content(style_name, flavor, c, w, top_h, mtype, label_top)
        canvas_svg = _render_canvas_preview(style_name, c, w, top_h, canvas_h, mtype, before_label, after_label)
        bot_svg = f'<g transform="translate(0, {top_h + canvas_h})">{_render_bottom_content(style_name, flavor, c, w, bot_h, caption or (url if mtype == "browser" else "Live Preview"))}</g>'
        inner = f"{top_svg}{canvas_svg}{bot_svg}"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%"{sr}>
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
