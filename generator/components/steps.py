"""
Quick Start numbered stepper component (Modern, Pixel, Sketch).

Layouts:
  * horizontal - up to 4 equal-width step cards with directional connectors
  * vertical   - stacked step rows with left rail connectors (auto-selected when >4 steps)
"""
from typing import Any, Dict, List, Optional

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    measure_sans_text_width,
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
    render_pixel_card,
    render_pixel_block_header,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_sketch_chassis,
    render_sketch_block_header,
    render_rough_rect,
    render_rough_line,
    render_rough_arrow,
    render_rough_circle,
)


def _default_steps() -> List[Dict[str, Any]]:
    return [
        {"num": "01", "title": "Install", "cmd": "pip install readme-kit", "desc": "Zero-dependency Python package"},
        {"num": "02", "title": "Init", "cmd": "readme-kit init --type modern", "desc": "Scaffold README.template.md"},
        {"num": "03", "title": "Compile", "cmd": "readme-kit compile README.template.md", "desc": "Generate adaptive SVGs"},
    ]


def _normalize_steps(items: Any) -> List[Dict[str, str]]:
    raw = list(items) if items else _default_steps()
    out: List[Dict[str, str]] = []
    for idx, it in enumerate(raw):
        if not isinstance(it, dict):
            continue
        num = str(it.get("num") or f"{idx + 1:02d}").strip()
        title = str(it.get("title") or it.get("label") or f"Step {idx + 1}").strip()
        cmd = str(it.get("cmd") or it.get("command") or "").strip()
        desc = str(it.get("desc") or it.get("subtitle") or "").strip()
        out.append({"num": num, "title": title, "cmd": cmd, "desc": desc})
    return out if out else _default_steps()


def _render_modern_steps(c, css_vars, steps, layout, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    prefix = "modern-steps"
    n = len(steps)
    pad_x = 22
    top = 60

    pill_text = escape_xml(f"{n} {'step' if n == 1 else 'steps'}")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, subtitle or "", c, x=20, y=18, max_width=width - pill_w - 60)

    parts = []
    if layout == "horizontal":
        conn_w = 24 if n <= 3 else 18
        card_w = (width - pad_x * 2 - (n - 1) * conn_w) / n
        has_desc = any(s["desc"] for s in steps)
        has_cmd = any(s["cmd"] for s in steps)
        card_h = 84 + (20 if has_desc else 0) + (28 if has_cmd else 0)
        height = top + card_h + 22

        for i, s in enumerate(steps):
            cx = pad_x + i * (card_w + conn_w)
            cy = top
            num_disp = clamp_sans_text_to_width(escape_xml(s["num"]), 24.0, 11)
            t_disp = clamp_sans_text_to_width(escape_xml(s["title"]), max(40.0, card_w - 66), 13)
            card_svg = (
                f'<rect x="{cx:.1f}" y="{cy}" width="{card_w:.1f}" height="{card_h}" rx="10" fill="{panel}" stroke="{border}" stroke-width="1"/>'
                f'<circle cx="{cx + 26:.1f}" cy="{cy + 26}" r="14" fill="{prim}" fill-opacity="0.16" stroke="{prim}" stroke-width="1.2"/>'
                f'<text x="{cx + 26:.1f}" y="{cy + 30}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="font-mono">{num_disp}</text>'
                f'<text x="{cx + 48:.1f}" y="{cy + 30}" fill="{text_main}" font-size="13" font-weight="700" class="font-sans">{t_disp}</text>'
            )
            cur_y = cy + 56
            if s["desc"]:
                d_disp = clamp_sans_text_to_width(escape_xml(s["desc"]), max(40.0, card_w - 28), 10.5)
                card_svg += f'<text x="{cx + 14:.1f}" y="{cur_y}" fill="{text_dim}" font-size="10.5" class="font-sans">{d_disp}</text>'
                cur_y += 22
            if s["cmd"]:
                cmd_y = cy + card_h - 38
                cmd_disp = clamp_text_to_width(escape_xml(f"$ {s['cmd']}"), max(40.0, card_w - 40), 10)
                card_svg += (
                    f'<rect x="{cx + 12:.1f}" y="{cmd_y}" width="{card_w - 24:.1f}" height="26" rx="6" fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
                    f'<text x="{cx + 21:.1f}" y="{cmd_y + 17}" fill="{acc}" font-size="10" class="font-mono">{cmd_disp}</text>'
                )
            parts.append(card_svg)
            if i < n - 1:
                ax1 = cx + card_w + 3
                ax2 = cx + card_w + conn_w - 5
                ay = cy + card_h / 2.0
                parts.append(
                    f'<line x1="{ax1:.1f}" y1="{ay:.1f}" x2="{ax2:.1f}" y2="{ay:.1f}" stroke="{prim}" stroke-width="1.5"/>'
                    f'<polygon points="{ax2:.1f},{ay - 4:.1f} {ax2 + 5:.1f},{ay:.1f} {ax2:.1f},{ay + 4:.1f}" fill="{prim}"/>'
                )
    else:
        row_h = 68
        row_gap = 12
        height = top + n * row_h + (n - 1) * row_gap + 22
        rail_x = pad_x + 18
        for i, s in enumerate(steps):
            ry = top + i * (row_h + row_gap)
            if i < n - 1:
                parts.append(
                    f'<line x1="{rail_x}" y1="{ry + 36}" x2="{rail_x}" y2="{ry + row_h + row_gap + 12}" stroke="{border}" stroke-width="1.5"/>'
                )
            num_disp = clamp_sans_text_to_width(escape_xml(s["num"]), 24.0, 11)
            card_x = pad_x + 48
            card_w = width - card_x - pad_x
            t_disp = clamp_sans_text_to_width(escape_xml(s["title"]), max(80.0, card_w * 0.45), 12.5)
            d_disp = clamp_sans_text_to_width(escape_xml(s["desc"]), max(60.0, card_w * 0.5), 10.5) if s["desc"] else ""
            row_svg = (
                f'<circle cx="{rail_x}" cy="{ry + 24}" r="15" fill="{prim}" fill-opacity="0.16" stroke="{prim}" stroke-width="1.3"/>'
                f'<text x="{rail_x}" y="{ry + 28}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="font-mono">{num_disp}</text>'
                f'<rect x="{card_x}" y="{ry}" width="{card_w}" height="{row_h}" rx="10" fill="{panel}" stroke="{border}" stroke-width="1"/>'
                f'<text x="{card_x + 16}" y="{ry + 24}" fill="{text_main}" font-size="12.5" font-weight="700" class="font-sans">{t_disp}</text>'
            )
            if d_disp:
                t_w = measure_sans_text_width(t_disp, 12.5)
                row_svg += f'<text x="{card_x + 28 + t_w:.1f}" y="{ry + 24}" fill="{text_dim}" font-size="10.5" class="font-sans">— {d_disp}</text>'
            if s["cmd"]:
                cmd_disp = clamp_text_to_width(escape_xml(f"$ {s['cmd']}"), max(80.0, card_w - 44), 10.5)
                row_svg += (
                    f'<rect x="{card_x + 14}" y="{ry + 35}" width="{card_w - 28}" height="24" rx="6" fill="{bg}" stroke="{border}" stroke-width="0.9"/>'
                    f'<text x="{card_x + 24}" y="{ry + 51}" fill="{acc}" font-size="10.5" class="font-mono">{cmd_disp}</text>'
                )
            parts.append(row_svg)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{MODERN_BASE_STYLES}
    </style>
{render_modern_defs(c, prefix)}
  </defs>
  {render_modern_chassis(width, height, prefix, bg)}
  {header}
  {pill}
  {"".join(parts)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_pixel_steps(flavor, c, css_vars, steps, layout, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    n = len(steps)
    pad_x = 18
    top = 56
    header = render_pixel_block_header(title, subtitle or "", flavor, c, width, right_tag=f"{n} STEPS")

    parts = []
    if layout == "horizontal":
        conn_w = 24 if n <= 3 else 18
        card_w = (width - pad_x * 2 - (n - 1) * conn_w) / n
        card_h = 114 if any(s["desc"] for s in steps) else 94
        height = top + card_h + 20
        for i, s in enumerate(steps):
            cx = pad_x + i * (card_w + conn_w)
            cy = top
            hull = render_pixel_card(cx, cy, card_w, card_h, flavor, c, highlight=(i == 0))
            num_disp = clamp_text_to_width(escape_xml(f"[{s['num']}]"), 44.0, 10.5)
            t_disp = clamp_text_to_width(escape_xml(s["title"].upper()), max(40.0, card_w - 72), 11.5)
            card_svg = (
                f'{hull}'
                f'<rect x="{cx + 12:.1f}" y="{cy + 12}" width="36" height="19" fill="{bg}" stroke="{prim}" stroke-width="1"/>'
                f'<text x="{cx + 30:.1f}" y="{cy + 25}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">{num_disp}</text>'
                f'<text x="{cx + 56:.1f}" y="{cy + 25}" fill="{text_main}" font-size="11.5" font-weight="700" class="font-px-mono">{t_disp}</text>'
            )
            if s["desc"]:
                d_disp = clamp_text_to_width(escape_xml(s["desc"]), max(40.0, card_w - 26), 9.5)
                card_svg += f'<text x="{cx + 12:.1f}" y="{cy + 52}" fill="{text_dim}" font-size="9.5" class="font-px-mono">{d_disp}</text>'
            if s["cmd"]:
                cmd_y = cy + card_h - 36
                cmd_disp = clamp_text_to_width(escape_xml(f"> {s['cmd']}"), max(40.0, card_w - 36), 9.5)
                card_svg += (
                    f'<rect x="{cx + 10:.1f}" y="{cmd_y}" width="{card_w - 20:.1f}" height="24" fill="{bg}" stroke="{border}" stroke-width="1"/>'
                    f'<text x="{cx + 17:.1f}" y="{cmd_y + 15}" fill="{acc}" font-size="9.5" class="font-px-mono">{cmd_disp}</text>'
                )
            parts.append(card_svg)
            if i < n - 1:
                ax1 = cx + card_w + 2
                ax2 = cx + card_w + conn_w - 5
                ay = cy + card_h / 2.0
                parts.append(
                    f'<line x1="{ax1:.1f}" y1="{ay:.1f}" x2="{ax2:.1f}" y2="{ay:.1f}" stroke="{prim}" stroke-width="1.5" stroke-dasharray="3 2"/>'
                    f'<polygon points="{ax2:.1f},{ay - 4:.1f} {ax2 + 5:.1f},{ay:.1f} {ax2:.1f},{ay + 4:.1f}" fill="{prim}"/>'
                )
    else:
        row_h = 66
        row_gap = 10
        height = top + n * row_h + (n - 1) * row_gap + 20
        rail_x = pad_x + 20
        for i, s in enumerate(steps):
            ry = top + i * (row_h + row_gap)
            if i < n - 1:
                parts.append(
                    f'<line x1="{rail_x}" y1="{ry + 36}" x2="{rail_x}" y2="{ry + row_h + row_gap + 12}" stroke="{prim}" stroke-width="1.5" stroke-dasharray="3 3"/>'
                )
            num_disp = clamp_text_to_width(escape_xml(s["num"]), 30.0, 10.5)
            card_x = pad_x + 48
            card_w = width - card_x - pad_x
            hull = render_pixel_card(card_x, ry, card_w, row_h, flavor, c, highlight=(i == 0))
            t_disp = clamp_text_to_width(escape_xml(s["title"].upper()), max(80.0, card_w * 0.45), 11.5)
            row_svg = (
                f'<rect x="{rail_x - 16}" y="{ry + 12}" width="32" height="24" fill="{bg}" stroke="{prim}" stroke-width="1.2"/>'
                f'<text x="{rail_x}" y="{ry + 28}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">{num_disp}</text>'
                f'{hull}'
                f'<text x="{card_x + 14}" y="{ry + 22}" fill="{text_main}" font-size="11.5" font-weight="700" class="font-px-mono">{t_disp}</text>'
            )
            if s["desc"]:
                tw = measure_mono_text_width(t_disp, 11.5)
                d_disp = clamp_text_to_width(escape_xml(f"// {s['desc']}"), max(60.0, card_w - tw - 38), 10)
                row_svg += f'<text x="{card_x + 22 + tw:.1f}" y="{ry + 22}" fill="{text_dim}" font-size="10" class="font-px-mono">{d_disp}</text>'
            if s["cmd"]:
                cmd_disp = clamp_text_to_width(escape_xml(f"> {s['cmd']}"), max(80.0, card_w - 38), 10)
                row_svg += (
                    f'<rect x="{card_x + 12}" y="{ry + 33}" width="{card_w - 24}" height="23" fill="{bg}" stroke="{border}" stroke-width="1"/>'
                    f'<text x="{card_x + 20}" y="{ry + 48}" fill="{acc}" font-size="10" class="font-px-mono">{cmd_disp}</text>'
                )
            parts.append(row_svg)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  {"".join(parts)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_steps(c, css_vars, steps, layout, title, subtitle, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    prefix = "sketch-steps"
    n = len(steps)
    pad_x = 24
    top = 60
    header = render_sketch_block_header(title, subtitle or "", c, width, right_tag=f"{n} steps", seed=700)

    parts = []
    if layout == "horizontal":
        conn_w = 28 if n <= 3 else 20
        card_w = (width - pad_x * 2 - (n - 1) * conn_w) / n
        card_h = 122 if any(s["desc"] for s in steps) else 100
        height = top + card_h + 24
        for i, s in enumerate(steps):
            cx = pad_x + i * (card_w + conn_w)
            cy = top
            box = render_rough_rect(cx, cy, card_w, card_h, border, stroke_width=1.3, fill=panel, rx=7, seed=710 + i * 10, overshoot=2.2)
            badge = render_rough_circle(cx + 26, cy + 26, r=14, stroke=prim, stroke_width=1.4, fill=bg, seed=715 + i * 10)
            num_disp = clamp_sans_text_to_width(escape_xml(s["num"]), 24.0, 11)
            t_disp = clamp_sans_text_to_width(escape_xml(s["title"]), max(40.0, card_w - 64), 13.5)
            card_svg = (
                f'{box}{badge}'
                f'<text x="{cx + 26:.1f}" y="{cy + 30}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="font-sketch">{num_disp}</text>'
                f'<text x="{cx + 48:.1f}" y="{cy + 30}" fill="{text_main}" font-size="13.5" font-weight="700" class="font-sketch">{t_disp}</text>'
            )
            if s["desc"]:
                d_disp = clamp_sans_text_to_width(escape_xml(s["desc"]), max(40.0, card_w - 28), 11)
                card_svg += f'<text x="{cx + 14:.1f}" y="{cy + 58}" fill="{text_dim}" font-size="11" class="font-sketch">{d_disp}</text>'
            if s["cmd"]:
                cmd_y = cy + card_h - 38
                cmd_box = render_rough_rect(cx + 10, cmd_y, card_w - 20, 26, acc, stroke_width=1.0, fill=bg, rx=4, seed=718 + i * 10, overshoot=1.5)
                cmd_disp = clamp_text_to_width(escape_xml(f"$ {s['cmd']}"), max(40.0, card_w - 36), 9.8)
                card_svg += f'{cmd_box}<text x="{cx + 18:.1f}" y="{cmd_y + 17}" fill="{text_main}" font-size="9.8" class="font-sketch-mono">{cmd_disp}</text>'
            parts.append(card_svg)
            if i < n - 1:
                parts.append(render_rough_arrow(cx + card_w + 3, cy + card_h / 2.0, cx + card_w + conn_w - 3, cy + card_h / 2.0, prim, stroke_width=1.4, arrow_size=7.0, seed=720 + i * 10))
    else:
        row_h = 70
        row_gap = 12
        height = top + n * row_h + (n - 1) * row_gap + 24
        rail_x = pad_x + 18
        for i, s in enumerate(steps):
            ry = top + i * (row_h + row_gap)
            if i < n - 1:
                parts.append(render_rough_arrow(rail_x, ry + 40, rail_x, ry + row_h + row_gap + 8, prim, stroke_width=1.2, arrow_size=6.0, seed=740 + i * 10))
            badge = render_rough_circle(rail_x, ry + 24, r=15, stroke=prim, stroke_width=1.4, fill=panel, seed=742 + i * 10)
            num_disp = clamp_sans_text_to_width(escape_xml(s["num"]), 24.0, 11)
            card_x = pad_x + 48
            card_w = width - card_x - pad_x
            box = render_rough_rect(card_x, ry, card_w, row_h, border, stroke_width=1.2, fill=panel, rx=7, seed=745 + i * 10, overshoot=2.0)
            t_disp = clamp_sans_text_to_width(escape_xml(s["title"]), max(80.0, card_w * 0.45), 13.5)
            row_svg = (
                f'{badge}'
                f'<text x="{rail_x}" y="{ry + 28}" fill="{prim}" font-size="11" font-weight="700" text-anchor="middle" class="font-sketch">{num_disp}</text>'
                f'{box}'
                f'<text x="{card_x + 16}" y="{ry + 24}" fill="{text_main}" font-size="13.5" font-weight="700" class="font-sketch">{t_disp}</text>'
            )
            if s["desc"]:
                tw = measure_sans_text_width(t_disp, 13.5)
                d_disp = clamp_sans_text_to_width(escape_xml(f"— {s['desc']}"), max(60.0, card_w - tw - 42), 11)
                row_svg += f'<text x="{card_x + 26 + tw:.1f}" y="{ry + 24}" fill="{text_dim}" font-size="11" class="font-sketch">{d_disp}</text>'
            if s["cmd"]:
                cmd_box = render_rough_rect(card_x + 14, ry + 35, card_w - 28, 25, acc, stroke_width=1.0, fill=bg, rx=4, seed=748 + i * 10, overshoot=1.4)
                cmd_disp = clamp_text_to_width(escape_xml(f"$ {s['cmd']}"), max(80.0, card_w - 44), 10)
                row_svg += f'{cmd_box}<text x="{card_x + 24}" y="{ry + 51}" fill="{text_main}" font-size="10" class="font-sketch-mono">{cmd_disp}</text>'
            parts.append(row_svg)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=705, tape=True)}
  {header}
  {"".join(parts)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_steps(
    items: Any = None,
    layout: str = "horizontal",
    title: str = "QUICK START",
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
    """Generates a numbered Quick Start stepper SVG in Modern, Pixel, or Sketch style."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    try:
        w = max(360, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    steps = _normalize_steps(items)
    lay = str(layout or "horizontal").strip().lower()
    if lay not in ("horizontal", "vertical"):
        lay = "horizontal"
    if lay == "horizontal" and len(steps) > 4:
        lay = "vertical"

    if style_name == "modern":
        return _render_modern_steps(c, css_vars, steps, lay, title, subtitle, w)
    if style_name == "sketch":
        return _render_sketch_steps(c, css_vars, steps, lay, title, subtitle, w)
    return _render_pixel_steps(resolve_pixel_flavor(theme_name), c, css_vars, steps, lay, title, subtitle, w)
