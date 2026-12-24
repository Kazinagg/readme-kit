"""
Benchmark bar chart and feature comparison matrix components (Modern geometry).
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
    render_rough_arrow,
    render_rough_star,
    render_rough_circle,
)


def _truthy(val: Any, default: bool = False) -> bool:
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in ("1", "true", "yes", "on")


def _parse_number(val: Any) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    m = re.search(r"-?\d+(?:\.\d+)?", str(val or "").replace(",", ""))
    return float(m.group(0)) if m else 0.0


def _format_num(val: float) -> str:
    if abs(val) >= 100 or val == int(val):
        return f"{val:.0f}" if abs(val) >= 10 or val == int(val) else f"{val:.1f}"
    if abs(val) >= 1:
        return f"{val:.2f}".rstrip("0").rstrip(".")
    return f"{val:.2f}"


# ---------------------------------------------------------------------------
# Benchmark Horizontal Bar Chart
# ---------------------------------------------------------------------------
def _default_benchmark() -> List[Dict[str, Any]]:
    return [
        {"label": "ReadmeKit", "value": 0.04, "highlight": True},
        {"label": "Manual SVG", "value": 0.65},
        {"label": "Headless Render", "value": 2.10},
        {"label": "CI Rebuild", "value": 4.80},
    ]


def _prepare_benchmark(items, lower_is_better, compare, sort):
    lib_flag = _truthy(lower_is_better, default=True)
    raw_items = list(items) if items else _default_benchmark()
    parsed = []
    for i, it in enumerate(raw_items):
        val_raw = it.get("value") if it.get("value") is not None else it.get("val")
        val_num = max(0.0, _parse_number(val_raw))
        parsed.append({
            "label": str(it.get("label") or it.get("name") or f"Item {i + 1}"),
            "value": val_num,
            "raw": str(val_raw) if val_raw is not None else _format_num(val_num),
            "highlight": _truthy(it.get("highlight")),
            "note": str(it.get("note") or ""),
        })
    sort_mode = str(sort or "none").strip().lower()
    if sort_mode == "asc":
        parsed.sort(key=lambda x: x["value"])
    elif sort_mode == "desc":
        parsed.sort(key=lambda x: x["value"], reverse=True)
    hl_indices = [i for i, p in enumerate(parsed) if p["highlight"]]
    if hl_indices:
        winner_idx = hl_indices[0]
    elif parsed:
        winner_idx = min(range(len(parsed)), key=lambda i: parsed[i]["value"]) if lib_flag else max(range(len(parsed)), key=lambda i: parsed[i]["value"])
        parsed[winner_idx]["highlight"] = True
    else:
        winner_idx = -1
    speed_badge_text = ""
    if winner_idx >= 0 and len(parsed) >= 2:
        w_val = parsed[winner_idx]["value"]
        others = [p["value"] for i, p in enumerate(parsed) if i != winner_idx and p["value"] > 0]
        cmp_mode = str(compare or "second").strip().lower()
        if others:
            if lib_flag:
                base = max(others) if cmp_mode == "slowest" else min(others)
                ratio = (base / w_val) if w_val > 0 else 0.0
                verb = "faster"
            else:
                base = min(others) if cmp_mode == "slowest" else max(others)
                ratio = (w_val / base) if base > 0 else 0.0
                verb = "higher"
            if ratio >= 1.05:
                r_str = f"{ratio:.0f}" if ratio >= 100 else f"{ratio:.1f}"
                speed_badge_text = f"{r_str}× {verb}"
    max_val = max((p["value"] for p in parsed), default=0.0)
    return parsed, (max_val if max_val > 0 else 1.0), speed_badge_text, lib_flag


def _render_pixel_benchmark(flavor, c, css_vars, parsed, max_val, speed_badge_text, lib_flag, title, unit, caption, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    success = c["success"]
    title_front = c.get("title_front", prim)

    label_col_w = 136
    pad_left = 20 + label_col_w + 14
    track_w = max(120, width - 26 - pad_left)
    top, row_h, bar_h = 62, 34, 16
    height = top + len(parsed) * row_h + 36
    unit_clean = escape_xml(str(unit or ""))
    subtitle_text = caption or ("LOWER IS BETTER" if lib_flag else "HIGHER IS BETTER")
    header = render_pixel_block_header(title, subtitle_text, flavor, c, width, right_tag=speed_badge_text.upper() if speed_badge_text else "", right_color=success, y=28)

    grid_svg = []
    ay1, ay2 = top - 6, top + len(parsed) * row_h + 2
    for step in range(5):
        frac = step / 4.0
        gx = pad_left + frac * track_w
        anchor = "start" if step == 0 else ("end" if step == 4 else "middle")
        grid_svg.append(
            f'<line x1="{gx:.1f}" y1="{ay1}" x2="{gx:.1f}" y2="{ay2}" stroke="{border}" stroke-width="1" stroke-dasharray="2 3" opacity="0.55"/>'
            f'<text x="{gx:.1f}" y="{ay2 + 15}" fill="{text_dim}" font-size="10" text-anchor="{anchor}" class="font-px-mono">{_format_num(max_val * frac)}{unit_clean}</text>'
        )
    rows_svg = []
    for i, p in enumerate(parsed):
        ry = top + i * row_h
        by = ry + (row_h - bar_h) / 2
        is_hl = p["highlight"]
        lbl_disp = clamp_text_to_width(escape_xml(p["label"].upper()), label_col_w - 6, 11)
        bar_w = max(0.0, (p["value"] / max_val) * track_w)
        if p["value"] > 0 and bar_w < 6:
            bar_w = 6.0
        val_text = f"{escape_xml(_format_num(p['value']))}{unit_clean}" + (f" ({escape_xml(p['note'])})" if p["note"] else "")
        val_w = measure_mono_text_width(val_text, 10.5)
        if bar_w + val_w + 14 <= track_w:
            vx, v_anchor, v_fill = pad_left + bar_w + 8, "start", (prim if is_hl else text_dim)
        else:
            vx, v_anchor, v_fill = pad_left + bar_w - 8, "end", (bg if is_hl else text_main)
        bar_svg = ""
        if bar_w > 0:
            if is_hl:
                cap_w = min(4.0, bar_w)
                bar_svg = f'<rect x="{pad_left}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h}" fill="{prim}"/><rect x="{pad_left + bar_w - cap_w:.1f}" y="{by:.1f}" width="{cap_w:.1f}" height="{bar_h}" fill="{acc}"/>'
            else:
                bar_svg = f'<rect x="{pad_left}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h}" fill="{border}" fill-opacity="0.65"/>'
        rows_svg.append(
            f'  <g id="px-bench-{i}">'
            f'<text x="{pad_left - 14}" y="{by + 12:.1f}" fill="{title_front if is_hl else text_dim}" font-size="11" font-weight="{"700" if is_hl else "500"}" text-anchor="end" class="font-px-mono">{lbl_disp}</text>'
            f'<rect x="{pad_left}" y="{by:.1f}" width="{track_w}" height="{bar_h}" fill="{bg}" stroke="{border}" stroke-width="1"/>'
            f'{bar_svg}'
            f'<text x="{vx:.1f}" y="{by + 12:.1f}" fill="{v_fill}" font-size="10.5" font-weight="{"700" if is_hl else "500"}" text-anchor="{v_anchor}" class="font-px-mono">{val_text}</text></g>'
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
  <line x1="16" y1="46" x2="{width - 16}" y2="46" stroke="{border}" stroke-width="1" stroke-dasharray="4 3"/>
  {"".join(grid_svg)}
{chr(10).join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_benchmark(c, css_vars, parsed, max_val, speed_badge_text, lib_flag, title, unit, caption, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    success = c["success"]
    tert = c.get("tertiary", "#FDE047")

    label_col_w = 136
    pad_left = 24 + label_col_w + 14
    track_w = max(120, width - 32 - pad_left)
    top, row_h, bar_h = 68, 38, 18
    height = top + len(parsed) * row_h + 40
    prefix = "benchSketch"
    unit_clean = escape_xml(str(unit or ""))
    subtitle_text = caption or ("lower is better" if lib_flag else "higher is better")
    header = render_sketch_block_header(title, subtitle_text, c, width, right_tag=speed_badge_text, right_color=success, seed=850)
    sep = render_rough_line(20, 52, width - 20, 52, stroke=border, stroke_width=1.1, jitter=0.9, double_stroke=False, seed=855, opacity=0.6)

    ay1, ay2 = top - 6, top + len(parsed) * row_h + 4
    y_axis = render_rough_arrow(pad_left, ay2 + 4, pad_left, ay1 - 6, stroke=border, stroke_width=1.4, arrow_size=5.5, seed=860)
    x_axis = render_rough_arrow(pad_left - 4, ay2, pad_left + track_w + 10, ay2, stroke=border, stroke_width=1.4, arrow_size=5.5, seed=865)
    grid_svg = []
    for step in range(5):
        frac = step / 4.0
        gx = pad_left + frac * track_w
        anchor = "start" if step == 0 else ("end" if step == 4 else "middle")
        if step > 0:
            grid_svg.append(f'<line x1="{gx:.1f}" y1="{ay1}" x2="{gx:.1f}" y2="{ay2}" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.35"/>')
        grid_svg.append(f'<text x="{gx:.1f}" y="{ay2 + 16}" fill="{text_dim}" font-size="10" text-anchor="{anchor}" class="font-sketch-mono">{_format_num(max_val * frac)}{unit_clean}</text>')

    rows_svg = []
    for i, p in enumerate(parsed):
        ry = top + i * row_h
        by = ry + (row_h - bar_h) / 2
        is_hl = p["highlight"]
        lbl_disp = clamp_sans_text_to_width(escape_xml(p["label"]), label_col_w - 6, 12)
        bar_w = max(0.0, (p["value"] / max_val) * track_w)
        if p["value"] > 0 and bar_w < 6:
            bar_w = 6.0
        val_text = f"{escape_xml(_format_num(p['value']))}{unit_clean}" + (f" ({escape_xml(p['note'])})" if p["note"] else "")
        val_w = measure_mono_text_width(val_text, 10.5)
        if bar_w + val_w + (26 if is_hl else 14) <= track_w:
            vx, v_anchor, v_fill = pad_left + bar_w + (22 if is_hl else 8), "start", (prim if is_hl else text_dim)
        else:
            vx, v_anchor, v_fill = pad_left + bar_w - 8, "end", text_main

        track_box = render_rough_rect(pad_left, by, track_w, bar_h, stroke=border, stroke_width=0.9, fill=panel, rx=3, seed=870 + i * 7, overshoot=0.8)
        bar_svg = ""
        if bar_w > 0:
            if is_hl:
                bar_svg = (
                    f'<rect x="{pad_left}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h}" rx="2" fill="url(#{prefix}-hatch)"/>'
                    + render_rough_rect(pad_left, by, bar_w, bar_h, stroke=prim, stroke_width=1.4, fill="none", rx=2, seed=890 + i, overshoot=1.0)
                    + (render_rough_star(pad_left + bar_w + 11, by + bar_h / 2, r=4.8, fill=tert, stroke=tert, seed=900 + i) if bar_w + val_w + 26 <= track_w else "")
                )
            else:
                bar_svg = (
                    f'<rect x="{pad_left}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h}" rx="2" fill="url(#{prefix}-crosshatch)" opacity="0.5"/>'
                    + render_rough_line(pad_left + bar_w, by, pad_left + bar_w, by + bar_h, stroke=border, stroke_width=1.2, double_stroke=False, seed=895 + i)
                )
        rows_svg.append(
            f'  <g id="sk-bench-{i}">'
            f'<text x="{pad_left - 14}" y="{by + 13:.1f}" fill="{prim if is_hl else text_dim}" font-size="12" font-weight="{"700" if is_hl else "500"}" text-anchor="end" class="font-sketch">{lbl_disp}</text>'
            f'{track_box}{bar_svg}'
            f'<text x="{vx:.1f}" y="{by + 13:.1f}" fill="{v_fill}" font-size="10.5" font-weight="{"700" if is_hl else "500"}" text-anchor="{v_anchor}" class="font-sketch-mono">{val_text}</text></g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=845)}
  {header}
  {sep}
  {"".join(grid_svg)}
  {y_axis}
  {x_axis}
{chr(10).join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_benchmark(
    items: Optional[List[Dict[str, Any]]] = None,
    title: str = "BENCHMARK",
    unit: str = "",
    lower_is_better: Any = True,
    caption: Optional[str] = None,
    compare: str = "second",
    sort: str = "none",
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
    Renders a horizontal comparison benchmark bar chart in Modern, Pixel (3 flavors), or Sketch.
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
    parsed, max_val, speed_badge_text, lib_flag = _prepare_benchmark(items, lower_is_better, compare, sort)

    if style_name == "sketch":
        return _render_sketch_benchmark(c, css_vars, parsed, max_val, speed_badge_text, lib_flag, title, unit, caption, width)
    if style_name != "modern":
        return _render_pixel_benchmark(resolve_pixel_flavor(theme_name), c, css_vars, parsed, max_val, speed_badge_text, lib_flag, title, unit, caption, width)

    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    success = c["success"]

    label_col_w = 136
    pad_left = 20 + label_col_w + 14
    pad_right = width - 28
    track_w = max(120, pad_right - pad_left)
    top = 68
    row_h = 36
    bar_h = 18
    height = top + len(parsed) * row_h + 38

    prefix = "modern-bench"
    unit_clean = escape_xml(str(unit or ""))
    subtitle_text = caption or ("LOWER IS BETTER" if lib_flag else "HIGHER IS BETTER")

    pills_svg = ""
    right_x = width - 20
    if speed_badge_text:
        p_svg, pw = render_modern_pill(right_x, 19, escape_xml(speed_badge_text), success, panel, font_size=10.5, anchor_right=True)
        pills_svg += p_svg
        right_x -= pw + 8
    header = render_modern_block_header(title, subtitle_text, c, max_width=right_x - 36)

    # Vertical dashed grid at 0/25/50/75/100%
    grid_svg = []
    axis_y1 = top - 6
    axis_y2 = top + len(parsed) * row_h + 2
    for step in range(5):
        frac = step / 4.0
        gx = pad_left + frac * track_w
        gv = max_val * frac
        g_lbl = f"{_format_num(gv)}{unit_clean}"
        anchor = "start" if step == 0 else ("end" if step == 4 else "middle")
        grid_svg.append(
            f'<line x1="{gx:.1f}" y1="{axis_y1}" x2="{gx:.1f}" y2="{axis_y2}" '
            f'stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>'
            f'<text x="{gx:.1f}" y="{axis_y2 + 16}" fill="{text_dim}" font-size="10" text-anchor="{anchor}" class="font-mono">{g_lbl}</text>'
        )

    rows_svg = []
    for i, p in enumerate(parsed):
        ry = top + i * row_h
        by = ry + (row_h - bar_h) / 2
        is_hl = p["highlight"]
        lbl_disp = clamp_sans_text_to_width(escape_xml(p["label"]), label_col_w - 6, 11.5)
        bar_w = max(0.0, (p["value"] / max_val) * track_w)
        if p["value"] > 0 and bar_w < 4:
            bar_w = 4.0

        val_text = f"{escape_xml(_format_num(p['value']))}{unit_clean}"
        if p["note"]:
            val_text = f"{val_text} ({escape_xml(p['note'])})"
        val_w = measure_mono_text_width(val_text, 11)

        if is_hl:
            bar_fill = f'fill="url(#{prefix}-accent-grad)"'
            lbl_col = text_main
            lbl_wt = "700"
            val_col = prim
        else:
            bar_fill = f'fill="{text_dim}" fill-opacity="0.35"'
            lbl_col = text_dim
            lbl_wt = "500"
            val_col = text_dim

        # Place value cleanly right of bar, or inside right edge if it would overflow
        if bar_w + val_w + 14 <= track_w:
            vx = pad_left + bar_w + 8
            v_anchor = "start"
            v_fill = val_col
        else:
            vx = pad_left + bar_w - 8
            v_anchor = "end"
            v_fill = bg if is_hl else text_main

        bar_rect = (
            f'<rect x="{pad_left}" y="{by:.1f}" width="{bar_w:.1f}" height="{bar_h}" rx="6" {bar_fill}/>'
            if bar_w > 0 else ""
        )

        rows_svg.append(
            f"""  <g id="bench-row-{i}">
    <text x="{pad_left - 14}" y="{by + 13:.1f}" fill="{lbl_col}" font-size="11.5" font-weight="{lbl_wt}" text-anchor="end" class="font-sans">{lbl_disp}</text>
    <rect x="{pad_left}" y="{by:.1f}" width="{track_w}" height="{bar_h}" rx="6" fill="{panel}"/>
    {bar_rect}
    <text x="{vx:.1f}" y="{by + 13:.1f}" fill="{v_fill}" font-size="11" font-weight="{'700' if is_hl else '500'}" text-anchor="{v_anchor}" class="font-mono">{val_text}</text>
  </g>"""
        )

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
  {pills_svg}
  <line x1="20" y1="54" x2="{width - 20}" y2="54" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>
  {"".join(grid_svg)}
{chr(10).join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


# ---------------------------------------------------------------------------
# Feature Comparison Matrix
# ---------------------------------------------------------------------------
def _default_comparison_cols() -> List[str]:
    return ["ReadmeKit*", "shields.io", "readme-stats", "Manual HTML"]


def _default_comparison_rows() -> List[Dict[str, Any]]:
    return [
        {"feature": "Theme-aware SVG (dark / light)", "values": "yes,partial,yes,no"},
        {"feature": "Zero external runtime service", "values": "yes,no,no,yes"},
        {"feature": "Full-width layout blocks", "values": "yes,no,partial,yes"},
        {"feature": "Offline / CI deterministic build", "values": "yes,no,no,yes"},
        {"feature": "Cost", "values": "Free,Free,Free,Free"},
    ]


def _render_cell(val: str, cx: float, cy: float, col_w: float, is_hl: bool, c: dict) -> str:
    low = str(val or "").strip().lower()
    success, warning = c["success"], c["warning"]
    panel, border = c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    if low in ("yes", "true", "y", "✓", "✔", "✅"):
        return (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8.5" fill="{success}" fill-opacity="0.18" stroke="{success}" stroke-width="1.2"/>'
            f'<path d="M {cx - 3.5:.1f} {cy + 0.2:.1f} L {cx - 1.0:.1f} {cy + 2.8:.1f} L {cx + 3.8:.1f} {cy - 2.6:.1f}" '
            f'fill="none" stroke="{success}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if low in ("no", "false", "n", "✗", "✕", "❌"):
        return (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8.5" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<path d="M {cx - 3:.1f} {cy - 3:.1f} L {cx + 3:.1f} {cy + 3:.1f} M {cx + 3:.1f} {cy - 3:.1f} L {cx - 3:.1f} {cy + 3:.1f}" '
            f'fill="none" stroke="{text_dim}" stroke-width="1.4" stroke-linecap="round"/>'
        )
    if low in ("partial", "~", "warn", "limited", "⚠", "half"):
        return (
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8.5" fill="{warning}" fill-opacity="0.18" stroke="{warning}" stroke-width="1.2"/>'
            f'<line x1="{cx - 3.5:.1f}" y1="{cy:.1f}" x2="{cx + 3.5:.1f}" y2="{cy:.1f}" '
            f'stroke="{warning}" stroke-width="1.8" stroke-linecap="round"/>'
        )

    disp = clamp_sans_text_to_width(escape_xml(str(val or "—")), col_w - 14, 11)
    return (
        f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{text_main if is_hl else text_dim}" '
        f'font-size="11" font-weight="{"700" if is_hl else "500"}" text-anchor="middle" class="font-sans">{disp}</text>'
    )


def _parse_comparison(columns, rows):
    if columns is None:
        raw_cols = _default_comparison_cols()
    elif isinstance(columns, str):
        raw_cols = [x.strip() for x in columns.split(",") if x.strip()]
    else:
        raw_cols = [str(x).strip() for x in columns if str(x).strip()]
    raw_cols = raw_cols[:6]
    if len(raw_cols) < 2:
        raw_cols = _default_comparison_cols()
    hl_idx, clean_cols = -1, []
    for idx, col in enumerate(raw_cols):
        if col.endswith("*"):
            hl_idx = idx
            clean_cols.append(col[:-1].strip() or col)
        else:
            clean_cols.append(col)
    return clean_cols, hl_idx, (list(rows) if rows else _default_comparison_rows())


def _render_pixel_comparison(flavor, c, css_vars, clean_cols, hl_idx, row_list, title, subtitle, width):
    prim = c["primary"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    success, warning = c["success"], c["warning"]
    title_front = c.get("title_front", prim)

    n_cols = len(clean_cols)
    pad_x = 18
    inner_w = width - pad_x * 2
    feat_ratio = 0.42 if n_cols == 2 else (0.38 if n_cols == 3 else (0.34 if n_cols == 4 else 0.30))
    feat_w = int(inner_w * feat_ratio)
    col_w = (inner_w - feat_w) / n_cols
    hdr_y, hdr_h, row_h = 60, 32, 34
    rows_top = hdr_y + hdr_h + 6
    height = rows_top + len(row_list) * row_h + 22
    header = render_pixel_block_header(title, subtitle or f"{n_cols} OPTIONS", flavor, c, width, y=28)

    hl_bg = ""
    if hl_idx >= 0:
        hx, hw, hh = pad_x + feat_w + hl_idx * col_w + 4, col_w - 8, hdr_h + 6 + len(row_list) * row_h + 2
        hl_bg = (
            f'<rect x="{hx:.1f}" y="{hdr_y - 4}" width="{hw:.1f}" height="{hh}" fill="{bg}" stroke="{prim}" stroke-width="1.5"/>'
            f'<line x1="{hx:.1f}" y1="{hdr_y - 4}" x2="{hx + hw:.1f}" y2="{hdr_y - 4}" stroke="{prim}" stroke-width="2.5"/>'
        )
    col_hdrs = [f'<text x="{pad_x + 8}" y="{hdr_y + 17}" fill="{text_dim}" font-size="10.5" font-weight="700" class="font-px-mono">FEATURE</text>']
    for i, cname in enumerate(clean_cols):
        cx = pad_x + feat_w + i * col_w + col_w / 2
        cd = clamp_text_to_width(escape_xml(cname.upper()), col_w - 18, 10.5)
        if i == hl_idx:
            col_hdrs.append(f'<text x="{cx:.1f}" y="{hdr_y + 17}" fill="{prim}" font-size="10.5" font-weight="700" text-anchor="middle" class="font-px-mono">[ {cd} ]</text>')
        else:
            col_hdrs.append(f'<text x="{cx:.1f}" y="{hdr_y + 17}" fill="{text_dim}" font-size="10.5" font-weight="600" text-anchor="middle" class="font-px-mono">{cd}</text>')

    rows_svg = []
    for r_idx, row in enumerate(row_list):
        ry, cy = rows_top + r_idx * row_h, rows_top + r_idx * row_h + row_h / 2
        if r_idx > 0:
            rows_svg.append(f'<line x1="{pad_x}" y1="{ry}" x2="{width - pad_x}" y2="{ry}" stroke="{border}" stroke-width="1" stroke-dasharray="3 3" opacity="0.6"/>')
        feat = str(row.get("feature") or row.get("label") or row.get("name") or f"Row {r_idx + 1}")
        rows_svg.append(f'<text x="{pad_x + 8}" y="{cy + 4:.1f}" fill="{text_main}" font-size="11" class="font-px-mono">{clamp_text_to_width(escape_xml(feat), feat_w - 16, 11)}</text>')
        rv = row.get("values")
        vals = [v.strip() for v in rv.split(",")] if isinstance(rv, str) else ([str(v).strip() for v in rv] if isinstance(rv, (list, tuple)) else [])
        for c_idx in range(n_cols):
            val = vals[c_idx] if c_idx < len(vals) else "—"
            low = val.lower()
            cx = pad_x + feat_w + c_idx * col_w + col_w / 2
            if low in ("yes", "true", "y", "✓", "✔", "✅"):
                rows_svg.append(f'<rect x="{cx - 8:.1f}" y="{cy - 8:.1f}" width="16" height="16" fill="{success}" fill-opacity="0.18" stroke="{success}" stroke-width="1.2"/><text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{success}" font-size="11" font-weight="700" text-anchor="middle" class="font-px-mono">✓</text>')
            elif low in ("no", "false", "n", "✗", "✕", "❌"):
                rows_svg.append(f'<rect x="{cx - 8:.1f}" y="{cy - 8:.1f}" width="16" height="16" fill="{bg}" stroke="{border}" stroke-width="1"/><text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{text_dim}" font-size="11" text-anchor="middle" class="font-px-mono">×</text>')
            elif low in ("partial", "~", "warn", "limited", "⚠", "half"):
                rows_svg.append(f'<rect x="{cx - 8:.1f}" y="{cy - 8:.1f}" width="16" height="16" fill="{warning}" fill-opacity="0.18" stroke="{warning}" stroke-width="1.2"/><text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{warning}" font-size="11" font-weight="700" text-anchor="middle" class="font-px-mono">~</text>')
            else:
                disp = clamp_text_to_width(escape_xml(val or "—"), col_w - 14, 10.5)
                rows_svg.append(f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{title_front if c_idx == hl_idx else text_dim}" font-size="10.5" font-weight="{"700" if c_idx == hl_idx else "500"}" text-anchor="middle" class="font-px-mono">{disp}</text>')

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
  {hl_bg}
  {"".join(col_hdrs)}
  {"".join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_comparison(c, css_vars, clean_cols, hl_idx, row_list, title, subtitle, width):
    prim = c["primary"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    success, warning = c["success"], c["warning"]

    n_cols = len(clean_cols)
    pad_x = 22
    inner_w = width - pad_x * 2
    feat_ratio = 0.42 if n_cols == 2 else (0.38 if n_cols == 3 else (0.34 if n_cols == 4 else 0.30))
    feat_w = int(inner_w * feat_ratio)
    col_w = (inner_w - feat_w) / n_cols
    hdr_y, hdr_h, row_h = 66, 34, 36
    rows_top = hdr_y + hdr_h + 6
    height = rows_top + len(row_list) * row_h + 24
    prefix = "compSketch"

    header = render_sketch_block_header(title, subtitle or f"{n_cols} options", c, width, seed=910)
    sep = render_rough_line(20, 52, width - 20, 52, stroke=border, stroke_width=1.1, jitter=0.9, double_stroke=False, seed=915, opacity=0.6)

    hl_bg = ""
    if hl_idx >= 0:
        hx, hw, hh = pad_x + feat_w + hl_idx * col_w + 4, col_w - 8, hdr_h + 6 + len(row_list) * row_h + 4
        hl_bg = render_rough_rect(hx, hdr_y - 4, hw, hh, stroke=prim, stroke_width=1.3, fill=panel, rx=6, seed=920, overshoot=1.5, fill_opacity=0.65)

    col_hdrs = [f'<text x="{pad_x + 8}" y="{hdr_y + 18}" fill="{text_dim}" font-size="11" font-weight="700" class="font-sketch">FEATURE</text>']
    for i, cname in enumerate(clean_cols):
        cx = pad_x + feat_w + i * col_w + col_w / 2
        cd = clamp_sans_text_to_width(escape_xml(cname), col_w - 22, 11.5)
        if i == hl_idx:
            bw = max(56, int(measure_sans_text_width(cd, 11.5) + 20))
            col_hdrs.append(
                render_rough_rect(cx - bw / 2, hdr_y + 1, bw, 22, stroke=prim, stroke_width=1.1, fill=bg, rx=5, seed=925 + i, overshoot=1.0)
                + f'<text x="{cx:.1f}" y="{hdr_y + 16}" fill="{prim}" font-size="11.5" font-weight="700" text-anchor="middle" class="font-sketch">{cd}</text>'
            )
        else:
            col_hdrs.append(f'<text x="{cx:.1f}" y="{hdr_y + 18}" fill="{text_dim}" font-size="11.5" font-weight="600" text-anchor="middle" class="font-sketch">{cd}</text>')

    rows_svg = []
    for r_idx, row in enumerate(row_list):
        ry, cy = rows_top + r_idx * row_h, rows_top + r_idx * row_h + row_h / 2
        if r_idx > 0:
            rows_svg.append(render_rough_line(pad_x, ry, width - pad_x, ry, stroke=border, stroke_width=0.9, double_stroke=False, seed=940 + r_idx, opacity=0.45))
        feat = str(row.get("feature") or row.get("label") or row.get("name") or f"Row {r_idx + 1}")
        rows_svg.append(f'<text x="{pad_x + 8}" y="{cy + 4:.1f}" fill="{text_main}" font-size="12" class="font-sketch">{clamp_sans_text_to_width(escape_xml(feat), feat_w - 18, 12)}</text>')
        rv = row.get("values")
        vals = [v.strip() for v in rv.split(",")] if isinstance(rv, str) else ([str(v).strip() for v in rv] if isinstance(rv, (list, tuple)) else [])
        for c_idx in range(n_cols):
            val = vals[c_idx] if c_idx < len(vals) else "—"
            low = val.lower()
            cx = pad_x + feat_w + c_idx * col_w + col_w / 2
            seed_c = 960 + r_idx * 11 + c_idx * 3
            if low in ("yes", "true", "y", "✓", "✔", "✅"):
                rows_svg.append(
                    render_rough_circle(cx, cy, r=8.5, stroke=success, stroke_width=1.2, fill=panel, seed=seed_c)
                    + f'<path d="M {cx - 3.5:.1f} {cy + 0.2:.1f} L {cx - 1.0:.1f} {cy + 2.8:.1f} L {cx + 3.8:.1f} {cy - 2.6:.1f}" fill="none" stroke="{success}" stroke-width="1.7" stroke-linecap="round"/>'
                )
            elif low in ("no", "false", "n", "✗", "✕", "❌"):
                rows_svg.append(
                    render_rough_circle(cx, cy, r=8.5, stroke=border, stroke_width=1.0, fill=bg, seed=seed_c)
                    + f'<path d="M {cx - 3:.1f} {cy - 3:.1f} L {cx + 3:.1f} {cy + 3:.1f} M {cx + 3:.1f} {cy - 3:.1f} L {cx - 3:.1f} {cy + 3:.1f}" fill="none" stroke="{text_dim}" stroke-width="1.5" stroke-linecap="round"/>'
                )
            elif low in ("partial", "~", "warn", "limited", "⚠", "half"):
                rows_svg.append(
                    render_rough_circle(cx, cy, r=8.5, stroke=warning, stroke_width=1.2, fill=panel, seed=seed_c)
                    + f'<line x1="{cx - 3.5:.1f}" y1="{cy:.1f}" x2="{cx + 3.5:.1f}" y2="{cy:.1f}" stroke="{warning}" stroke-width="1.8" stroke-linecap="round"/>'
                )
            else:
                disp = clamp_sans_text_to_width(escape_xml(val or "—"), col_w - 14, 11.5)
                rows_svg.append(f'<text x="{cx:.1f}" y="{cy + 4:.1f}" fill="{prim if c_idx == hl_idx else text_dim}" font-size="11.5" font-weight="{"700" if c_idx == hl_idx else "500"}" text-anchor="middle" class="font-sketch">{disp}</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=905)}
  {header}
  {sep}
  {hl_bg}
  {"".join(col_hdrs)}
  {"".join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_comparison(
    columns: Any = None,
    rows: Optional[List[Dict[str, Any]]] = None,
    title: str = "COMPARISON",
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
    Renders a feature comparison matrix in Modern, Pixel (3 flavors), or Sketch.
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
    clean_cols, hl_idx, row_list = _parse_comparison(columns, rows)

    if style_name == "sketch":
        return _render_sketch_comparison(c, css_vars, clean_cols, hl_idx, row_list, title, subtitle, width)
    if style_name != "modern":
        return _render_pixel_comparison(resolve_pixel_flavor(theme_name), c, css_vars, clean_cols, hl_idx, row_list, title, subtitle, width)

    prim = c["primary"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    n_cols = len(clean_cols)
    pad_x = 20
    inner_w = width - pad_x * 2
    feat_ratio = 0.42 if n_cols == 2 else (0.38 if n_cols == 3 else (0.34 if n_cols == 4 else 0.30))
    feat_w = int(inner_w * feat_ratio)
    col_w = (inner_w - feat_w) / n_cols

    hdr_y = 66
    hdr_h = 34
    row_h = 36
    rows_top = hdr_y + hdr_h + 6
    height = rows_top + len(row_list) * row_h + 22
    prefix = "modern-comp"

    header = render_modern_block_header(title, subtitle or f"{n_cols} options", c, max_width=width - 60)

    # Highlight column backdrop sits behind headers and cells
    hl_backdrop = ""
    if hl_idx >= 0:
        hx = pad_x + feat_w + hl_idx * col_w + 4
        hw = col_w - 8
        hh = hdr_h + 6 + len(row_list) * row_h + 4
        hl_backdrop = (
            f'<rect x="{hx:.1f}" y="{hdr_y - 4}" width="{hw:.1f}" height="{hh}" rx="10" '
            f'fill="{panel}" fill-opacity="0.72" stroke="{prim}" stroke-opacity="0.45" stroke-width="1.2"/>'
        )

    # Column headers
    col_headers = [
        f'<text x="{pad_x + 8}" y="{hdr_y + 18}" fill="{text_dim}" font-size="10.5" font-weight="700" letter-spacing="0.06em" class="font-sans">FEATURE</text>'
    ]
    for i, cname in enumerate(clean_cols):
        cx = pad_x + feat_w + i * col_w + col_w / 2
        c_disp = clamp_sans_text_to_width(escape_xml(cname), col_w - 22, 11)
        if i == hl_idx:
            p_svg, _ = render_modern_pill(cx + measure_sans_text_width(c_disp, 11) / 2 + 11, hdr_y + 2, c_disp, prim, bg, font_size=11, height=22, anchor_right=True)
            col_headers.append(p_svg)
        else:
            col_headers.append(
                f'<text x="{cx:.1f}" y="{hdr_y + 18}" fill="{text_dim}" font-size="11" font-weight="600" text-anchor="middle" class="font-sans">{c_disp}</text>'
            )

    # Rows
    rows_svg = []
    for r_idx, row in enumerate(row_list):
        ry = rows_top + r_idx * row_h
        cy = ry + row_h / 2
        if r_idx > 0:
            rows_svg.append(
                f'<line x1="{pad_x}" y1="{ry}" x2="{width - pad_x}" y2="{ry}" '
                f'stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>'
            )

        feat = str(row.get("feature") or row.get("label") or row.get("name") or f"Row {r_idx + 1}")
        f_disp = clamp_sans_text_to_width(escape_xml(feat), feat_w - 18, 11.5)
        rows_svg.append(
            f'<text x="{pad_x + 8}" y="{cy + 4:.1f}" fill="{text_main}" font-size="11.5" font-weight="500" class="font-sans">{f_disp}</text>'
        )

        raw_vals = row.get("values")
        if isinstance(raw_vals, str):
            vals = [v.strip() for v in raw_vals.split(",")]
        elif isinstance(raw_vals, (list, tuple)):
            vals = [str(v).strip() for v in raw_vals]
        else:
            vals = []

        for c_idx in range(n_cols):
            val = vals[c_idx] if c_idx < len(vals) else "—"
            cx = pad_x + feat_w + c_idx * col_w + col_w / 2
            rows_svg.append(_render_cell(val, cx, cy, col_w, c_idx == hl_idx, c))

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
  <line x1="20" y1="54" x2="{width - 20}" y2="54" stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>
  {hl_backdrop}
  {"".join(col_headers)}
  {"".join(rows_svg)}
</svg>"""
    validate_svg(svg)
    return svg
