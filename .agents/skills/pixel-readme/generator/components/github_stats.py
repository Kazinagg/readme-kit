"""
GitHub Account Stats & Contribution Heatmap components (Modern, Pixel, Sketch).

Provides deterministic offline fallback seeded by SHA-256 of username so previews
and tests are reproducible without network access, while supporting live GitHub
REST/GraphQL updates when `auto_fetch=True`.
"""
import hashlib
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

from generator.themes import resolve_theme, normalize_style_and_theme
from generator.layout import (
    measure_mono_text_width,
    clamp_text_to_width,
    measure_sans_text_width,
    clamp_sans_text_to_width,
)
from generator.github_api import fetch_user_stats, fetch_user_contributions, format_count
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
    render_rough_circle,
    render_rough_line,
)

_MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _deterministic_user_stats(username: str) -> Dict[str, Any]:
    digest = hashlib.sha256(str(username or "readme-kit").encode("utf-8")).digest()
    stars = 120 + (digest[0] * 7 + digest[1])
    commits = 420 + (digest[2] * 5 + digest[3] * 2)
    prs = 28 + (digest[4] % 110)
    issues = 18 + (digest[5] % 75)
    repos = 12 + (digest[6] % 48)
    followers = 45 + (digest[7] * 3)
    streak = 7 + (digest[8] % 64)
    return {
        "username": str(username or "Kazinagg").lstrip("@"),
        "stars": stars,
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "repos": repos,
        "followers": followers,
        "streak": streak,
    }


def _compute_rank(stars: int, commits: int, prs: int, issues: int, repos: int) -> Tuple[str, float]:
    score = (
        min(1.0, stars / 1500.0) * 0.30
        + min(1.0, commits / 1800.0) * 0.32
        + min(1.0, prs / 120.0) * 0.16
        + min(1.0, issues / 80.0) * 0.10
        + min(1.0, repos / 50.0) * 0.12
    )
    score = max(0.25, min(0.98, score))
    if score >= 0.88:
        return "S+", score
    if score >= 0.78:
        return "A+", score
    if score >= 0.65:
        return "A", score
    if score >= 0.50:
        return "B+", score
    return "B", score


def _int_or(val: Any, default: int) -> int:
    if val is None or val == "":
        return default
    try:
        return max(0, int(str(val).replace(",", "").strip()))
    except (TypeError, ValueError):
        return default


def _resolve_stats_data(
    username: str,
    stats: Optional[Dict[str, Any]],
    auto_fetch: bool,
    stars, commits, prs, issues, repos, streak, followers, rank,
) -> Dict[str, Any]:
    clean_user = str(username or "Kazinagg").strip().lstrip("@") or "Kazinagg"
    data = _deterministic_user_stats(clean_user)

    if auto_fetch:
        try:
            fetched, err = fetch_user_stats(clean_user)
        except Exception:
            fetched, err = None, "error"
        if fetched and not err:
            for k in ("stars", "commits", "prs", "issues", "repos", "followers", "streak"):
                if fetched.get(k) is not None:
                    data[k] = int(fetched[k])

    if isinstance(stats, dict):
        for k in ("stars", "commits", "prs", "issues", "repos", "followers", "streak"):
            if stats.get(k) is not None:
                data[k] = _int_or(stats[k], data[k])

    data["stars"] = _int_or(stars, data["stars"])
    data["commits"] = _int_or(commits, data["commits"])
    data["prs"] = _int_or(prs, data["prs"])
    data["issues"] = _int_or(issues, data["issues"])
    data["repos"] = _int_or(repos, data["repos"])
    data["followers"] = _int_or(followers, data["followers"])
    data["streak"] = _int_or(streak, data["streak"])

    auto_grade, progress = _compute_rank(data["stars"], data["commits"], data["prs"], data["issues"], data["repos"])
    data["rank"] = str(rank).strip().upper() if rank else auto_grade
    data["progress"] = progress
    data["username"] = clean_user
    return data


def _metric_rows(d: Dict[str, Any]) -> List[Tuple[str, str]]:
    return [
        ("Total Stars", format_count(d["stars"])),
        ("Commits (1Y)", format_count(d["commits"])),
        ("Pull Requests", format_count(d["prs"])),
        ("Issues", format_count(d["issues"])),
        ("Public Repos", format_count(d["repos"])),
        ("Current Streak", f"{d['streak']}d"),
    ]


def _render_modern_stats(c, css_vars, d, title, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    prefix = "modern-ghstats"
    height = 196

    pill_text = escape_xml(f"RANK {d['rank']}")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, f"@{d['username']}", c, x=20, y=18, max_width=width - pill_w - 60)

    ring_panel_w = min(200, int(width * 0.26))
    grid_w = width - 40 - ring_panel_w - 18
    cols, rows = 3, 2
    gap_x, gap_y = 12, 12
    cell_w = (grid_w - (cols - 1) * gap_x) / cols
    cell_h = 54
    gx0, gy0 = 20, 62

    cells = []
    for idx, (lbl, val) in enumerate(_metric_rows(d)):
        col = idx % cols
        row = idx // cols
        cx = gx0 + col * (cell_w + gap_x)
        cy = gy0 + row * (cell_h + gap_y)
        ld = clamp_sans_text_to_width(escape_xml(lbl), max(40.0, cell_w - 20), 10)
        vd = clamp_text_to_width(escape_xml(val), max(40.0, cell_w - 20), 17)
        cells.append(
            f'<rect x="{cx:.1f}" y="{cy}" width="{cell_w:.1f}" height="{cell_h}" rx="10" fill="{panel}" stroke="{border}" stroke-width="1"/>'
            f'<text x="{cx + 12:.1f}" y="{cy + 20}" fill="{text_dim}" font-size="10" font-weight="600" class="font-sans">{ld}</text>'
            f'<text x="{cx + 12:.1f}" y="{cy + 42}" fill="{text_main}" font-size="17" font-weight="700" class="font-mono">{vd}</text>'
        )

    rx = width - 20 - ring_panel_w
    ry = 62
    rh = cell_h * 2 + gap_y
    rcx = rx + ring_panel_w / 2.0
    rcy = ry + rh / 2.0
    radius = 38.0
    circ = 2.0 * math.pi * radius
    dash = circ * d["progress"]
    rank_disp = clamp_sans_text_to_width(escape_xml(d["rank"]), 56.0, 22)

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
  {"".join(cells)}
  <rect x="{rx}" y="{ry}" width="{ring_panel_w}" height="{rh}" rx="12" fill="{panel}" stroke="{border}" stroke-width="1"/>
  <circle cx="{rcx:.1f}" cy="{rcy:.1f}" r="{radius}" fill="none" stroke="{border}" stroke-opacity="0.45" stroke-width="7"/>
  <circle cx="{rcx:.1f}" cy="{rcy:.1f}" r="{radius}" fill="none" stroke="url(#{prefix}-accent-grad)" stroke-width="7" stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 {rcx:.1f} {rcy:.1f})"/>
  <text x="{rcx:.1f}" y="{rcy + 5:.1f}" fill="{text_main}" font-size="22" font-weight="800" text-anchor="middle" class="font-sans">{rank_disp}</text>
  <text x="{rcx:.1f}" y="{rcy + 20:.1f}" fill="{text_dim}" font-size="9.5" text-anchor="middle" class="font-mono">{int(d["progress"] * 100)}%</text>
</svg>"""
    validate_svg(svg)
    return svg


def _render_pixel_stats(flavor, c, css_vars, d, title, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    height = 192
    header = render_pixel_block_header(title, f"@{d['username']}", flavor, c, width, right_tag=f"RANK {d['rank']}")

    ring_panel_w = min(190, int(width * 0.25))
    grid_w = width - 36 - ring_panel_w - 14
    cols, rows = 3, 2
    gap_x, gap_y = 10, 10
    cell_w = (grid_w - (cols - 1) * gap_x) / cols
    cell_h = 54
    gx0, gy0 = 18, 58

    cells = []
    for idx, (lbl, val) in enumerate(_metric_rows(d)):
        col = idx % cols
        row = idx // cols
        cx = gx0 + col * (cell_w + gap_x)
        cy = gy0 + row * (cell_h + gap_y)
        hull = render_pixel_card(cx, cy, cell_w, cell_h, flavor, c, highlight=(idx == 0))
        ld = clamp_text_to_width(escape_xml(lbl.upper()), max(40.0, cell_w - 20), 9)
        vd = clamp_text_to_width(escape_xml(val), max(40.0, cell_w - 20), 16)
        cells.append(
            f'{hull}'
            f'<text x="{cx + 12:.1f}" y="{cy + 20}" fill="{text_dim}" font-size="9" class="font-px-mono">{ld}</text>'
            f'<text x="{cx + 12:.1f}" y="{cy + 42}" fill="{prim if idx == 0 else text_main}" font-size="16" font-weight="700" class="font-px-mono">{vd}</text>'
        )

    rx = width - 18 - ring_panel_w
    ry = 58
    rh = cell_h * 2 + gap_y
    r_hull = render_pixel_card(rx, ry, ring_panel_w, rh, flavor, c, highlight=True)
    rcx = rx + ring_panel_w / 2.0
    rcy = ry + rh / 2.0
    rank_disp = clamp_text_to_width(escape_xml(d["rank"]), 56.0, 24)
    # Segmented pixel score bar inside rank box
    seg_n = 10
    lit_n = max(1, int(round(d["progress"] * seg_n)))
    seg_w = 10
    seg_gap = 3
    bar_total = seg_n * seg_w + (seg_n - 1) * seg_gap
    bx0 = rcx - bar_total / 2.0
    segs = "".join(
        f'<rect x="{bx0 + i * (seg_w + seg_gap):.1f}" y="{rcy + 24:.1f}" width="{seg_w}" height="8" fill="{prim if i < lit_n else bg}" stroke="{border if i >= lit_n else prim}" stroke-width="0.8"/>'
        for i in range(seg_n)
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
  {"".join(cells)}
  {r_hull}
  <text x="{rcx:.1f}" y="{ry + 24}" fill="{acc}" font-size="9.5" font-weight="700" text-anchor="middle" class="font-px-mono">[DEV RANK]</text>
  <text x="{rcx:.1f}" y="{rcy + 8:.1f}" fill="{prim}" font-size="28" font-weight="700" text-anchor="middle" class="font-px-mono">{rank_disp}</text>
  {segs}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_stats(c, css_vars, d, title, width):
    prim, acc = c["primary"], c["accent"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    prefix = "sketch-ghstats"
    height = 204
    header = render_sketch_block_header(title, f"@{d['username']}", c, width, right_tag=f"Rank {d['rank']}", seed=800)

    ring_panel_w = min(200, int(width * 0.25))
    grid_w = width - 48 - ring_panel_w - 16
    cols, rows = 3, 2
    gap_x, gap_y = 12, 12
    cell_w = (grid_w - (cols - 1) * gap_x) / cols
    cell_h = 56
    gx0, gy0 = 24, 62

    cells = []
    for idx, (lbl, val) in enumerate(_metric_rows(d)):
        col = idx % cols
        row = idx // cols
        cx = gx0 + col * (cell_w + gap_x)
        cy = gy0 + row * (cell_h + gap_y)
        box = render_rough_rect(cx, cy, cell_w, cell_h, border, stroke_width=1.2, fill=panel, rx=6, seed=810 + idx * 7, overshoot=2.0)
        ld = clamp_sans_text_to_width(escape_xml(lbl), max(40.0, cell_w - 20), 10.5)
        vd = clamp_sans_text_to_width(escape_xml(val), max(40.0, cell_w - 20), 17.5)
        cells.append(
            f'{box}'
            f'<text x="{cx + 12:.1f}" y="{cy + 20}" fill="{text_dim}" font-size="10.5" class="font-sketch">{ld}</text>'
            f'<text x="{cx + 12:.1f}" y="{cy + 44}" fill="{prim if idx == 0 else text_main}" font-size="17.5" font-weight="700" class="font-sketch">{vd}</text>'
        )

    rx = width - 24 - ring_panel_w
    ry = 62
    rh = cell_h * 2 + gap_y
    rbox = render_rough_rect(rx, ry, ring_panel_w, rh, acc, stroke_width=1.3, fill=panel, rx=8, seed=850, overshoot=2.2)
    rcx = rx + ring_panel_w / 2.0
    rcy = ry + rh / 2.0
    circ1 = render_rough_circle(rcx, rcy, r=38, stroke=prim, stroke_width=2.0, fill=bg, seed=855)
    circ2 = render_rough_circle(rcx, rcy, r=32, stroke=acc, stroke_width=1.0, fill="none", seed=860)
    rank_disp = clamp_sans_text_to_width(escape_xml(d["rank"]), 52.0, 24)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=805, tape=True)}
  {header}
  {"".join(cells)}
  {rbox}
  {circ1}
  {circ2}
  <text x="{rcx:.1f}" y="{rcy + 7:.1f}" fill="{prim}" font-size="24" font-weight="700" text-anchor="middle" class="font-sketch">{rank_disp}</text>
  <text x="{rcx:.1f}" y="{rcy + 22:.1f}" fill="{text_dim}" font-size="10" text-anchor="middle" class="font-sketch">{int(d["progress"] * 100)}%</text>
</svg>"""
    validate_svg(svg)
    return svg


def generate_github_stats(
    username: str = "Kazinagg",
    title: str = "GITHUB STATS",
    stats: Optional[Dict[str, Any]] = None,
    auto_fetch: bool = False,
    rank: Optional[str] = None,
    streak=None,
    stars=None,
    commits=None,
    prs=None,
    issues=None,
    repos=None,
    followers=None,
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a GitHub account stats card SVG in Modern, Pixel, or Sketch style."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    try:
        w = max(460, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    data = _resolve_stats_data(
        username, stats, bool(auto_fetch), stars, commits, prs, issues, repos, streak, followers, rank,
    )
    if style_name == "modern":
        return _render_modern_stats(c, css_vars, data, title, w)
    if style_name == "sketch":
        return _render_sketch_stats(c, css_vars, data, title, w)
    return _render_pixel_stats(resolve_pixel_flavor(theme_name), c, css_vars, data, title, w)


# ---------------------------------------------------------------------------
# Contribution Heatmap
# ---------------------------------------------------------------------------
def _deterministic_heatmap(username: str, weeks: int) -> Dict[str, Any]:
    seed_bytes = hashlib.sha256(f"heatmap:{username}".encode("utf-8")).digest()
    grid: List[List[int]] = []
    total = 0
    flat: List[int] = []
    for wi in range(weeks):
        col: List[int] = []
        for di in range(7):
            h = hashlib.sha256(seed_bytes + bytes([wi % 256, di])).digest()
            val = h[0] % 100
            if val < 28:
                lvl = 0
            elif val < 54:
                lvl = 1
            elif val < 76:
                lvl = 2
            elif val < 91:
                lvl = 3
            else:
                lvl = 4
            col.append(lvl)
            cnt = 0 if lvl == 0 else lvl * 2 + (h[1] % 3)
            total += cnt
            flat.append(cnt)
        grid.append(col)

    # Trailing streak
    streak = 0
    for cnt in reversed(flat):
        if cnt > 0:
            streak += 1
        else:
            break
    if streak == 0:
        streak = 3 + (seed_bytes[0] % 12)

    today = datetime(2026, 12, 25, tzinfo=timezone.utc).date()
    start_day = today - timedelta(days=weeks * 7 - 1)
    months: List[Tuple[int, str]] = []
    last_m = -1
    for wi in range(weeks):
        d0 = start_day + timedelta(days=wi * 7)
        if d0.month - 1 != last_m:
            months.append((wi, _MONTH_NAMES[d0.month - 1]))
            last_m = d0.month - 1

    return {"grid": grid, "total": total, "streak": streak, "months": months, "weeks": weeks}


def _resolve_heatmap_data(username, weeks, data, auto_fetch, total, streak) -> Dict[str, Any]:
    clean_user = str(username or "Kazinagg").strip().lstrip("@") or "Kazinagg"
    try:
        wk = max(12, min(int(weeks or 26), 52))
    except (TypeError, ValueError):
        wk = 26

    res = None
    if isinstance(data, list) and data and isinstance(data[0], list):
        grid = []
        tot = 0
        for col in data[-wk:]:
            c7 = [max(0, min(4, int(v))) for v in col[:7]]
            while len(c7) < 7:
                c7.append(0)
            grid.append(c7)
            tot += sum(c7)
        months = [(i, _MONTH_NAMES[(i // 4) % 12]) for i in range(0, len(grid), 4)]
        res = {"grid": grid, "total": tot, "streak": 0, "months": months, "weeks": len(grid)}
    elif auto_fetch:
        try:
            fetched, err = fetch_user_contributions(clean_user, weeks=wk)
        except Exception:
            fetched, err = None, "error"
        if fetched and not err and fetched.get("grid"):
            res = fetched

    if res is None:
        res = _deterministic_heatmap(clean_user, wk)

    if total is not None and total != "":
        res["total"] = _int_or(total, res["total"])
    if streak is not None and streak != "":
        res["streak"] = _int_or(streak, res["streak"])
    res["username"] = clean_user
    return res


def _heatmap_geometry(width: int, weeks: int):
    left_m = 48
    right_m = 24
    avail = max(120, width - left_m - right_m)
    gap = 3 if weeks <= 36 else 2
    cell = max(6.0, min(22.0, (avail - (weeks - 1) * gap) / max(1, weeks)))
    grid_w = weeks * cell + (weeks - 1) * gap
    # Center grid slightly within available area
    gx0 = left_m + max(0.0, (avail - grid_w) / 2.0)
    return gx0, cell, gap, grid_w


def _render_modern_heatmap(c, css_vars, hm, title, width):
    prim, panel, border = c["primary"], c["panel"], c["border"]
    bg, text_main, text_dim = c["bg"], c["text_main"], c["text_dim"]
    prefix = "modern-heatmap"
    weeks = len(hm["grid"])
    gx0, cell, gap, grid_w = _heatmap_geometry(width, weeks)
    gy0 = 76
    grid_h = 7 * cell + 6 * gap
    footer_y = gy0 + grid_h + 26
    height = int(footer_y + 18)

    opacities = [0.0, 0.28, 0.52, 0.76, 1.0]
    pill_text = escape_xml(f"{hm['total']:,} contrib")
    pill, pill_w = render_modern_pill(width - 20, 19, pill_text, prim, panel, font_size=10.5, anchor_right=True)
    header = render_modern_block_header(title, f"@{hm['username']}", c, x=20, y=18, max_width=width - pill_w - 60)

    # Month labels
    month_svg = []
    last_mx = -40.0
    for wi, mname in hm["months"]:
        mx = gx0 + wi * (cell + gap)
        if mx - last_mx >= 28:
            month_svg.append(f'<text x="{mx:.1f}" y="{gy0 - 10}" fill="{text_dim}" font-size="9.5" class="font-mono">{escape_xml(mname)}</text>')
            last_mx = mx

    # Weekday labels
    day_svg = []
    for di, dname in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        dy = gy0 + di * (cell + gap) + cell * 0.72
        day_svg.append(f'<text x="{gx0 - 8:.1f}" y="{dy:.1f}" fill="{text_dim}" font-size="9.5" text-anchor="end" class="font-mono">{dname}</text>')

    cells_svg = []
    rx = min(3.0, cell * 0.24)
    for wi, col in enumerate(hm["grid"]):
        cx = gx0 + wi * (cell + gap)
        for di, lvl in enumerate(col):
            cy = gy0 + di * (cell + gap)
            if lvl <= 0:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="{rx:.1f}" fill="{panel}" stroke="{border}" stroke-width="0.6" stroke-opacity="0.6"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="{rx:.1f}" fill="{prim}" fill-opacity="{opacities[min(4, lvl)]}"/>'
                )

    # Legend Less -> More
    leg_x = width - 24 - 134
    leg_y = footer_y - 10
    legend = [f'<text x="{leg_x - 8}" y="{footer_y - 1}" fill="{text_dim}" font-size="9.5" text-anchor="end" class="font-sans">Less</text>']
    for i, op in enumerate(opacities):
        lx = leg_x + i * 14
        if i == 0:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" rx="2" fill="{panel}" stroke="{border}" stroke-width="0.7"/>')
        else:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" rx="2" fill="{prim}" fill-opacity="{op}"/>')
    legend.append(f'<text x="{leg_x + 76}" y="{footer_y - 1}" fill="{text_dim}" font-size="9.5" class="font-sans">More</text>')

    foot_text = f"Streak: {hm['streak']}d  ·  {weeks} weeks"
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
  {"".join(month_svg)}
  {"".join(day_svg)}
  {"".join(cells_svg)}
  <text x="24" y="{footer_y - 1}" fill="{text_dim}" font-size="10" class="font-mono">{escape_xml(foot_text)}</text>
  {"".join(legend)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_pixel_heatmap(flavor, c, css_vars, hm, title, width):
    prim, panel, border = c["primary"], c["panel"], c["border"]
    bg, text_dim = c["bg"], c["text_dim"]
    weeks = len(hm["grid"])
    gx0, cell, gap, _ = _heatmap_geometry(width, weeks)
    gy0 = 72
    grid_h = 7 * cell + 6 * gap
    footer_y = gy0 + grid_h + 24
    height = int(footer_y + 18)
    opacities = [0.0, 0.28, 0.52, 0.76, 1.0]

    header = render_pixel_block_header(title, f"@{hm['username']}", flavor, c, width, right_tag=f"{hm['total']:,} TOTAL")
    month_svg = []
    last_mx = -40.0
    for wi, mname in hm["months"]:
        mx = gx0 + wi * (cell + gap)
        if mx - last_mx >= 30:
            month_svg.append(f'<text x="{mx:.1f}" y="{gy0 - 10}" fill="{text_dim}" font-size="9" class="font-px-mono">{escape_xml(mname.upper())}</text>')
            last_mx = mx
    day_svg = []
    for di, dname in ((1, "MON"), (3, "WED"), (5, "FRI")):
        dy = gy0 + di * (cell + gap) + cell * 0.72
        day_svg.append(f'<text x="{gx0 - 8:.1f}" y="{dy:.1f}" fill="{text_dim}" font-size="8.5" text-anchor="end" class="font-px-mono">{dname}</text>')

    cells_svg = []
    for wi, col in enumerate(hm["grid"]):
        cx = gx0 + wi * (cell + gap)
        for di, lvl in enumerate(col):
            cy = gy0 + di * (cell + gap)
            if lvl <= 0:
                cells_svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{panel}" stroke="{border}" stroke-width="0.7"/>')
            else:
                cells_svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{prim}" fill-opacity="{opacities[min(4, lvl)]}"/>')

    leg_x = width - 20 - 134
    leg_y = footer_y - 10
    legend = [f'<text x="{leg_x - 8}" y="{footer_y - 1}" fill="{text_dim}" font-size="9" text-anchor="end" class="font-px-mono">LESS</text>']
    for i, op in enumerate(opacities):
        lx = leg_x + i * 14
        if i == 0:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" fill="{panel}" stroke="{border}" stroke-width="0.8"/>')
        else:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" fill="{prim}" fill-opacity="{op}"/>')
    legend.append(f'<text x="{leg_x + 76}" y="{footer_y - 1}" fill="{text_dim}" font-size="9" class="font-px-mono">MORE</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
  {render_pixel_chassis(width, height, flavor, c)}
  {header}
  {"".join(month_svg)}
  {"".join(day_svg)}
  {"".join(cells_svg)}
  <text x="20" y="{footer_y - 1}" fill="{text_dim}" font-size="9.5" class="font-px-mono">STREAK: {hm['streak']}D // {weeks}W</text>
  {"".join(legend)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_heatmap(c, css_vars, hm, title, width):
    prim, panel, border = c["primary"], c["panel"], c["border"]
    bg, text_dim = c["bg"], c["text_dim"]
    prefix = "sketch-heatmap"
    weeks = len(hm["grid"])
    gx0, cell, gap, grid_w = _heatmap_geometry(width, weeks)
    gy0 = 76
    grid_h = 7 * cell + 6 * gap
    footer_y = gy0 + grid_h + 26
    height = int(footer_y + 20)
    opacities = [0.0, 0.25, 0.45, 0.68, 0.90]

    header = render_sketch_block_header(title, f"@{hm['username']}", c, width, right_tag=f"{hm['total']:,}", seed=900)
    month_svg = []
    last_mx = -40.0
    for wi, mname in hm["months"]:
        mx = gx0 + wi * (cell + gap)
        if mx - last_mx >= 32:
            month_svg.append(f'<text x="{mx:.1f}" y="{gy0 - 10}" fill="{text_dim}" font-size="10.5" class="font-sketch">{escape_xml(mname)}</text>')
            last_mx = mx
    day_svg = []
    for di, dname in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        dy = gy0 + di * (cell + gap) + cell * 0.72
        day_svg.append(f'<text x="{gx0 - 8:.1f}" y="{dy:.1f}" fill="{text_dim}" font-size="10" text-anchor="end" class="font-sketch">{dname}</text>')

    cells_svg = []
    for wi, col in enumerate(hm["grid"]):
        cx = gx0 + wi * (cell + gap)
        for di, lvl in enumerate(col):
            cy = gy0 + di * (cell + gap)
            lvl_c = min(4, max(0, lvl))
            if lvl_c == 0:
                cells_svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{panel}" stroke="{border}" stroke-width="0.7" stroke-opacity="0.75"/>')
            elif lvl_c <= 2:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{prim}" fill-opacity="{opacities[lvl_c]}" stroke="{border}" stroke-width="0.6" stroke-opacity="0.5"/>'
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="url(#{prefix}-hatch)"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{prim}" fill-opacity="{opacities[lvl_c]}" stroke="{border}" stroke-width="0.6" stroke-opacity="0.5"/>'
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="url(#{prefix}-crosshatch)"/>'
                )

    frame_outline = render_rough_rect(gx0 - 6, gy0 - 5, grid_w + 12, grid_h + 10, border, stroke_width=1.0, fill="none", rx=5, seed=915, overshoot=1.8)
    leg_x = width - 26 - 134
    leg_y = footer_y - 10
    legend = [f'<text x="{leg_x - 8}" y="{footer_y - 1}" fill="{text_dim}" font-size="10.5" text-anchor="end" class="font-sketch">Less</text>']
    for i, op in enumerate(opacities):
        lx = leg_x + i * 14
        if i == 0:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" rx="2" fill="{panel}" stroke="{border}" stroke-width="0.8"/>')
        else:
            legend.append(f'<rect x="{lx}" y="{leg_y}" width="10" height="10" rx="2" fill="{prim}" fill-opacity="{op}" stroke="{border}" stroke-width="0.5"/>')
    legend.append(f'<text x="{leg_x + 76}" y="{footer_y - 1}" fill="{text_dim}" font-size="10.5" class="font-sketch">More</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
  {render_sketch_chassis(width, height, prefix, c, seed=905, tape=True)}
  {header}
  {"".join(month_svg)}
  {"".join(day_svg)}
  {frame_outline}
  {"".join(cells_svg)}
  <text x="26" y="{footer_y - 1}" fill="{text_dim}" font-size="11" class="font-sketch">Streak: {hm['streak']}d · {weeks} weeks</text>
  {"".join(legend)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_heatmap(
    username: str = "Kazinagg",
    title: str = "CONTRIBUTION HEATMAP",
    weeks: int = 26,
    data=None,
    auto_fetch: bool = False,
    total=None,
    streak=None,
    width: int = 850,
    style: Optional[str] = None,
    theme: Optional[str] = None,
    mode: str = "auto",
    primary: Optional[str] = None,
    accent: Optional[str] = None,
    preset: Optional[str] = None,
    tertiary: Optional[str] = None,
) -> str:
    """Generates a GitHub contribution heatmap SVG (12-52 weeks x 7 days) in Modern, Pixel, or Sketch style."""
    style_name, theme_name = normalize_style_and_theme(style=style, theme=theme)
    c, css_vars = resolve_theme(
        style=style_name, theme=theme_name, mode=mode,
        primary=primary, accent=accent, preset=preset, tertiary=tertiary,
    )
    try:
        w = max(460, int(width or 850))
    except (TypeError, ValueError):
        w = 850

    hm = _resolve_heatmap_data(username, weeks, data, bool(auto_fetch), total, streak)
    if style_name == "modern":
        return _render_modern_heatmap(c, css_vars, hm, title, w)
    if style_name == "sketch":
        return _render_sketch_heatmap(c, css_vars, hm, title, w)
    return _render_pixel_heatmap(resolve_pixel_flavor(theme_name), c, css_vars, hm, title, w)
