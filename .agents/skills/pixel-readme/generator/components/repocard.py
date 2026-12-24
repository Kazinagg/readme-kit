"""
Repository showcase cards component (Modern geometry).

Renders GitHub pinned-repo style cards in a 1-3 column grid, with optional
auto-fetching via generator.github_api.fetch_repo_data() and silent offline fallback.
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
from generator.github_api import fetch_repo_data
from generator.components.base import (
    escape_xml,
    validate_svg,
    MODERN_BASE_STYLES,
    render_modern_defs,
    render_modern_pill,
    PIXEL_BASE_STYLES,
    resolve_pixel_flavor,
    render_pixel_card,
    SKETCH_BASE_STYLES,
    render_sketch_defs,
    render_rough_rect,
    render_rough_line,
    render_rough_star,
    render_rough_circle,
)

LANG_COLORS = {
    "python": "#3572A5",
    "typescript": "#3178C6",
    "javascript": "#F1E05A",
    "rust": "#DEA584",
    "go": "#00ADD8",
    "c++": "#F34B7D",
    "cpp": "#F34B7D",
    "c": "#555555",
    "c#": "#178600",
    "java": "#B07219",
    "kotlin": "#A97BFF",
    "swift": "#F05138",
    "ruby": "#701516",
    "php": "#4F5D95",
    "html": "#E34C26",
    "css": "#563D7C",
    "shell": "#89E051",
    "bash": "#89E051",
    "dart": "#00B4AB",
    "zig": "#EC915C",
    "vue": "#41B883",
    "svelte": "#FF3E00",
    "lua": "#000080",
    "r": "#198CE7",
    "julia": "#A270BA",
    "elixir": "#6E4A7E",
    "scala": "#C22D40",
}


def _truthy(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val or "").strip().lower() in ("1", "true", "yes", "on")


def _format_count(val: Any) -> str:
    if val is None or val == "":
        return "0"
    if isinstance(val, str):
        s = val.strip()
        if any(ch in s.lower() for ch in ("k", "m")):
            return s
        try:
            num = float(s.replace(",", ""))
        except ValueError:
            return s
    else:
        try:
            num = float(val)
        except (TypeError, ValueError):
            return str(val)
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    if num >= 1000:
        return f"{num / 1000:.1f}k"
    return str(int(round(num)))


def _split_repo(repo_str: str):
    cleaned = str(repo_str or "").strip().strip("/")
    if "/" in cleaned:
        owner, name = cleaned.split("/", 1)
        return owner.strip(), name.strip()
    return "", cleaned


def _default_repocards() -> List[Dict[str, Any]]:
    return [
        {
            "repo": "Kazinagg/readme-kit",
            "desc": "Modular SVG design system for GitHub repositories and developer profiles.",
            "lang": "Python",
            "stars": "1.6k",
            "forks": "142",
            "license": "MIT",
        },
        {
            "repo": "astral-sh/uv",
            "desc": "An extremely fast Python package and project manager, written in Rust.",
            "lang": "Rust",
            "stars": "45k",
            "forks": "1.2k",
            "license": "Apache-2.0",
        },
    ]


def resolve_repocard_items(
    items: Optional[List[Dict[str, Any]]] = None,
    repos: Any = None,
    auto_fetch: bool = False,
) -> List[Dict[str, Any]]:
    """
    Normalizes repo card entries and optionally hydrates missing metadata from GitHub API.
    Explicit fields supplied by the user always take precedence over API data.
    """
    raw_list: List[Dict[str, Any]] = []
    if items:
        raw_list = [dict(x) for x in items]
    elif repos:
        if isinstance(repos, str):
            repo_names = [r.strip() for r in repos.split(",") if r.strip()]
        else:
            repo_names = [str(r).strip() for r in repos if str(r).strip()]
        raw_list = [{"repo": r} for r in repo_names]
    else:
        raw_list = _default_repocards()

    resolved: List[Dict[str, Any]] = []
    for entry in raw_list:
        repo_full = str(entry.get("repo") or entry.get("name") or "").strip()
        if not repo_full:
            continue
        rec = dict(entry)
        rec["repo"] = repo_full

        if auto_fetch and "/" in repo_full:
            try:
                data, err = fetch_repo_data(repo_full)
            except Exception:
                data, err = None, "error"
            if data and not err:
                if not rec.get("desc") and not rec.get("description") and data.get("description"):
                    rec["desc"] = data["description"]
                if not rec.get("lang") and not rec.get("language") and data.get("language"):
                    rec["lang"] = data["language"]
                if rec.get("stars") is None and data.get("stars") is not None:
                    rec["stars"] = data["stars"]
                if rec.get("forks") is None and data.get("forks") is not None:
                    rec["forks"] = data["forks"]
                if not rec.get("license") and data.get("license"):
                    rec["license"] = data["license"]

        owner, name = _split_repo(rec["repo"])
        resolved.append({
            "repo": rec["repo"],
            "owner": rec.get("owner") or owner,
            "name": name or rec["repo"],
            "desc": rec.get("desc") or rec.get("description") or "Open source repository on GitHub.",
            "lang": rec.get("lang") or rec.get("language") or "",
            "stars": _format_count(rec.get("stars")),
            "forks": _format_count(rec.get("forks")),
            "license": rec.get("license") or "",
        })
    return resolved


def _render_pixel_repocard(flavor, c, css_vars, resolved, cols, width):
    prim, acc = c["primary"], c["accent"]
    bg, border = c["bg"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    title_front = c.get("title_front", prim)

    gap, pad_x, card_h = 12, 2, 120
    card_w = (width - pad_x * 2 - (cols - 1) * gap) / cols
    rows_n = (len(resolved) + cols - 1) // cols
    total_h = rows_n * card_h + (rows_n - 1) * gap + 6
    repo_icon = get_tech_icon_svg("repo")
    star_icon = get_tech_icon_svg("star")
    fork_icon = get_tech_icon_svg("fork")

    cards = []
    for idx, r in enumerate(resolved):
        x = pad_x + (idx % cols) * (card_w + gap)
        y = 3 + (idx // cols) * (card_h + gap)
        hull = render_pixel_card(x, y, card_w, card_h, flavor, c, highlight=(idx == 0 and len(resolved) > 1))

        lic_svg, lic_w = "", 0
        if r["license"]:
            lc = escape_xml(str(r["license"]).upper())
            lic_w = max(42, int(measure_mono_text_width(lc, 9) + 12))
            lx = x + card_w - lic_w - 12
            lic_svg = f'<rect x="{lx:.1f}" y="{y + 13}" width="{lic_w}" height="17" fill="{bg}" stroke="{border}" stroke-width="1"/><text x="{lx + lic_w / 2:.1f}" y="{y + 25}" fill="{text_dim}" font-size="9" font-weight="700" text-anchor="middle" class="font-px-mono">{lc}</text>'

        avail_tw = card_w - 44 - (lic_w + 12 if lic_w else 0)
        owner_p = f"{r['owner']}/" if r["owner"] else ""
        owner_disp, nx = "", x + 34
        if owner_p:
            ow = measure_mono_text_width(owner_p, 11)
            if ow < avail_tw * 0.55:
                owner_disp = escape_xml(owner_p)
                nx = x + 34 + ow
                avail_tw -= ow
        name_disp = clamp_text_to_width(escape_xml(r["name"]), max(40, avail_tw), 12)
        desc_lines = wrap_text_to_lines(r["desc"], card_w - 30, 10.5, max_lines=2)
        desc_svg = "".join(f'<text x="{x + 14:.1f}" y="{y + 52 + li * 15}" fill="{text_dim}" font-size="10.5" class="font-px-mono">{escape_xml(ln)}</text>' for li, ln in enumerate(desc_lines))

        fy, fx = y + card_h - 16, x + 14
        foot = [f'<line x1="{x + 14:.1f}" y1="{y + card_h - 34}" x2="{x + card_w - 14:.1f}" y2="{y + card_h - 34}" stroke="{border}" stroke-width="1" stroke-dasharray="3 3"/>']
        if r["lang"]:
            lcol = LANG_COLORS.get(r["lang"].strip().lower(), prim)
            foot.append(f'<rect x="{fx:.1f}" y="{fy - 8}" width="8" height="8" fill="{lcol}"/><text x="{fx + 13:.1f}" y="{fy}" fill="{text_main}" font-size="10" class="font-px-mono">{escape_xml(r["lang"])}</text>')
            fx += 13 + measure_mono_text_width(r["lang"], 10) + 14
        foot.append(f'<g transform="translate({fx:.1f}, {fy - 10}) scale(0.62)" color="{acc}">{star_icon}</g><text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10" class="font-px-mono">{escape_xml(r["stars"])}</text>')
        fx += 15 + measure_mono_text_width(r["stars"], 10) + 14
        foot.append(f'<g transform="translate({fx:.1f}, {fy - 10}) scale(0.62)" color="{text_dim}">{fork_icon}</g><text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10" class="font-px-mono">{escape_xml(r["forks"])}</text>')

        cards.append(
            f'  <g id="px-repocard-{idx}">{hull}'
            f'<g transform="translate({x + 13:.1f}, {y + 15}) scale(0.75)" color="{prim}">{repo_icon}</g>'
            + (f'<text x="{x + 34:.1f}" y="{y + 26}" fill="{text_dim}" font-size="11" class="font-px-mono">{owner_disp}</text>' if owner_disp else '')
            + f'<text x="{nx:.1f}" y="{y + 26}" fill="{title_front}" font-size="12" font-weight="700" class="font-px-mono">{name_disp}</text>'
            f'{lic_svg}{desc_svg}{"".join(foot)}</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%" shape-rendering="crispEdges">
  <defs>
    <style>
      {css_vars}
{PIXEL_BASE_STYLES}
    </style>
  </defs>
{chr(10).join(cards)}
</svg>"""
    validate_svg(svg)
    return svg


def _render_sketch_repocard(c, css_vars, resolved, cols, width):
    prim = c["primary"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]
    tert = c.get("tertiary", "#FDE047")

    gap, pad_x, card_h = 14, 3, 126
    card_w = (width - pad_x * 2 - (cols - 1) * gap) / cols
    rows_n = (len(resolved) + cols - 1) // cols
    total_h = rows_n * card_h + (rows_n - 1) * gap + 12
    prefix = "repocardSketch"
    repo_icon = get_tech_icon_svg("repo")
    fork_icon = get_tech_icon_svg("fork")

    cards = []
    for idx, r in enumerate(resolved):
        x = pad_x + (idx % cols) * (card_w + gap)
        y = 6 + (idx // cols) * (card_h + gap)
        hull = render_rough_rect(x, y, card_w, card_h, stroke=prim if idx == 0 else border, stroke_width=1.4, fill=bg, rx=6, seed=1010 + idx * 23, overshoot=2.0)
        tape = f'<polygon points="{x + card_w / 2 - 22:.1f} {y - 5}, {x + card_w / 2 + 22:.1f} {y - 5}, {x + card_w / 2 + 18:.1f} {y + 7}, {x + card_w / 2 - 26:.1f} {y + 7}" fill="url(#{prefix}-tape)" stroke="{tert}" stroke-width="0.7" opacity="0.85"/>' if idx == 0 else ""

        lic_svg, lic_w = "", 0
        if r["license"]:
            lc = escape_xml(str(r["license"]).upper())
            lic_w = max(44, int(measure_sans_text_width(lc, 9.5) + 16))
            lx = x + card_w - lic_w - 14
            lic_svg = render_rough_rect(lx, y + 14, lic_w, 18, stroke=border, stroke_width=0.9, fill=panel, rx=4, seed=1030 + idx, overshoot=1.0) + f'<text x="{lx + lic_w / 2:.1f}" y="{y + 27}" fill="{text_dim}" font-size="9.5" font-weight="600" text-anchor="middle" class="font-sketch">{lc}</text>'

        avail_tw = card_w - 46 - (lic_w + 12 if lic_w else 0)
        owner_p = f"{r['owner']} / " if r["owner"] else ""
        owner_disp, nx = "", x + 36
        if owner_p:
            ow = measure_sans_text_width(owner_p, 11.5)
            if ow < avail_tw * 0.55:
                owner_disp = escape_xml(owner_p)
                nx = x + 36 + ow
                avail_tw -= ow
        name_disp = clamp_sans_text_to_width(escape_xml(r["name"]), max(40, avail_tw), 13)
        desc_lines = wrap_sans_text_to_lines(r["desc"], card_w - 32, 11.5, max_lines=2)
        desc_svg = "".join(f'<text x="{x + 16:.1f}" y="{y + 56 + li * 16}" fill="{text_dim}" font-size="11.5" class="font-sketch">{escape_xml(ln)}</text>' for li, ln in enumerate(desc_lines))

        fy, fx = y + card_h - 18, x + 16
        foot = [render_rough_line(x + 14, y + card_h - 36, x + card_w - 14, y + card_h - 36, stroke=border, stroke_width=0.9, double_stroke=False, seed=1040 + idx, opacity=0.5)]
        if r["lang"]:
            lcol = LANG_COLORS.get(r["lang"].strip().lower(), prim)
            foot.append(render_rough_circle(fx + 4, fy - 4, r=4.2, stroke=lcol, stroke_width=1.2, fill=lcol, seed=1050 + idx) + f'<text x="{fx + 14:.1f}" y="{fy}" fill="{text_main}" font-size="11" class="font-sketch">{escape_xml(r["lang"])}</text>')
            fx += 14 + measure_sans_text_width(r["lang"], 11) + 16
        foot.append(render_rough_star(fx + 5, fy - 4, r=4.8, fill=tert, stroke=tert, seed=1060 + idx) + f'<text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10.5" class="font-sketch-mono">{escape_xml(r["stars"])}</text>')
        fx += 15 + len(r["stars"]) * 6.8 + 14
        foot.append(f'<g transform="translate({fx:.1f}, {fy - 10}) scale(0.62)" color="{text_dim}">{fork_icon}</g><text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10.5" class="font-sketch-mono">{escape_xml(r["forks"])}</text>')

        cards.append(
            f'  <g id="sk-repocard-{idx}">{hull}{tape}'
            f'<g transform="translate({x + 14:.1f}, {y + 17}) scale(0.8)" color="{text_dim}">{repo_icon}</g>'
            + (f'<text x="{x + 36:.1f}" y="{y + 29}" fill="{text_dim}" font-size="11.5" class="font-sketch">{owner_disp}</text>' if owner_disp else '')
            + f'<text x="{nx:.1f}" y="{y + 29}" fill="{prim}" font-size="13" font-weight="700" class="font-sketch">{name_disp}</text>'
            f'{lic_svg}{desc_svg}{"".join(foot)}</g>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%">
  <defs>
    <style>
      {css_vars}
{SKETCH_BASE_STYLES}
    </style>
{render_sketch_defs(c, prefix)}
  </defs>
{chr(10).join(cards)}
</svg>"""
    validate_svg(svg)
    return svg


def generate_repocard(
    items: Optional[List[Dict[str, Any]]] = None,
    repos: Any = None,
    columns: int = 2,
    auto_fetch: Any = False,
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
    Renders a 1-3 column grid of GitHub repository showcase cards in Modern, Pixel, or Sketch.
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
    resolved = resolve_repocard_items(items=items, repos=repos, auto_fetch=_truthy(auto_fetch))
    if not resolved:
        resolved = resolve_repocard_items(items=_default_repocards(), auto_fetch=False)

    try:
        cols = max(1, min(int(columns), 3))
    except (TypeError, ValueError):
        cols = 2
    if len(resolved) == 1:
        cols = 1

    if style_name == "sketch":
        return _render_sketch_repocard(c, css_vars, resolved, cols, width)
    if style_name != "modern":
        return _render_pixel_repocard(resolve_pixel_flavor(theme_name), c, css_vars, resolved, cols, width)

    prim = c["primary"]
    bg, panel, border = c["bg"], c["panel"], c["border"]
    text_main, text_dim = c["text_main"], c["text_dim"]

    gap = 14
    pad_x = 2
    usable_w = width - pad_x * 2
    card_w = (usable_w - (cols - 1) * gap) / cols
    card_h = 124
    rows_n = (len(resolved) + cols - 1) // cols
    total_h = rows_n * card_h + (rows_n - 1) * gap + 6

    repo_icon = get_tech_icon_svg("repo")
    star_icon = get_tech_icon_svg("star")
    fork_icon = get_tech_icon_svg("fork")

    cards_svg: List[str] = []
    for idx, r in enumerate(resolved):
        row = idx // cols
        col = idx % cols
        x = pad_x + col * (card_w + gap)
        y = 3 + row * (card_h + gap)

        # License pill (optional, top-right)
        lic_markup = ""
        lic_w = 0
        if r["license"]:
            lic_clean = escape_xml(str(r["license"]).upper())
            lic_markup, lic_w = render_modern_pill(
                x + card_w - 14,
                y + 15,
                lic_clean,
                text_dim,
                panel,
                font_size=9,
                height=18,
                weight=600,
                anchor_right=True,
            )

        # Repo title: owner / name
        avail_title_w = card_w - 46 - (lic_w + 12 if lic_w else 0)
        owner_prefix = f"{r['owner']} / " if r["owner"] else ""
        owner_disp = ""
        name_x = x + 36
        if owner_prefix:
            owner_w = measure_sans_text_width(owner_prefix, 11.5)
            if owner_w < avail_title_w * 0.55:
                owner_disp = escape_xml(owner_prefix)
                name_x = x + 36 + owner_w
                avail_title_w -= owner_w
        name_disp = clamp_sans_text_to_width(escape_xml(r["name"]), max(40, avail_title_w), 12.5)

        title_svg = (
            f'<g transform="translate({x + 14:.1f}, {y + 17}) scale(0.8)" color="{text_dim}">{repo_icon}</g>'
            + (
                f'<text x="{x + 36:.1f}" y="{y + 29}" fill="{text_dim}" font-size="11.5" font-weight="500" class="font-sans">{owner_disp}</text>'
                if owner_disp else ""
            )
            + f'<text x="{name_x:.1f}" y="{y + 29}" fill="{prim}" font-size="12.5" font-weight="700" class="font-sans">{name_disp}</text>'
        )

        # Description (2 lines max)
        desc_lines = wrap_sans_text_to_lines(r["desc"], card_w - 32, 11, max_lines=2)
        desc_svg = "".join(
            f'<text x="{x + 16:.1f}" y="{y + 56 + li * 16}" fill="{text_dim}" font-size="11" class="font-sans">{escape_xml(ln)}</text>'
            for li, ln in enumerate(desc_lines)
        )

        # Footer divider + language / stars / forks
        fy = y + card_h - 18
        fx = x + 16
        footer_parts = [
            f'<line x1="{x + 16:.1f}" y1="{y + card_h - 36}" x2="{x + card_w - 16:.1f}" y2="{y + card_h - 36}" '
            f'stroke="{border}" stroke-width="1" stroke-dasharray="3 4" opacity="0.45"/>'
        ]
        if r["lang"]:
            lang_col = LANG_COLORS.get(r["lang"].strip().lower(), prim)
            lang_disp = escape_xml(r["lang"])
            footer_parts.append(
                f'<circle cx="{fx + 4:.1f}" cy="{fy - 4}" r="4" fill="{lang_col}"/>'
                f'<text x="{fx + 13:.1f}" y="{fy}" fill="{text_main}" font-size="10.5" font-weight="500" class="font-sans">{lang_disp}</text>'
            )
            fx += 13 + measure_sans_text_width(r["lang"], 10.5) + 16

        stars_s = escape_xml(r["stars"])
        footer_parts.append(
            f'<g transform="translate({fx:.1f}, {fy - 10}) scale(0.62)" color="{text_dim}">{star_icon}</g>'
            f'<text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10.5" font-weight="500" class="font-mono">{stars_s}</text>'
        )
        fx += 15 + len(r["stars"]) * 6.8 + 14

        forks_s = escape_xml(r["forks"])
        footer_parts.append(
            f'<g transform="translate({fx:.1f}, {fy - 10}) scale(0.62)" color="{text_dim}">{fork_icon}</g>'
            f'<text x="{fx + 15:.1f}" y="{fy}" fill="{text_dim}" font-size="10.5" font-weight="500" class="font-mono">{forks_s}</text>'
        )

        cards_svg.append(
            f"""  <g id="repocard-{idx}">
    <rect x="{x:.1f}" y="{y}" width="{card_w:.1f}" height="{card_h}" rx="12" fill="{bg}" stroke="{border}" stroke-width="1.2"/>
    {title_svg}
    {lic_markup}
    {desc_svg}
    {"".join(footer_parts)}
  </g>"""
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_h}" width="100%" height="100%">
  <defs>
{render_modern_defs(c, "modern-repocard")}
    <style>
      {css_vars}
{MODERN_BASE_STYLES}
    </style>
  </defs>
{chr(10).join(cards_svg)}
</svg>"""
    validate_svg(svg)
    return svg
