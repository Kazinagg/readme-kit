"""
Deterministic full-matrix SVG asset generator for docs/index.html.
Generates ALL 34 catalog showcase items (covering all 29 block types)
x 5 canonical themes (cyberpunk, tactical, tokyo, modern, sketch)
x 2 display modes (dark, light) = 340 validated SVGs, and removes stale orphans.
"""

import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from generator.components import (
    generate_header,
    generate_footer,
    generate_callout,
    generate_frame,
    generate_chip,
    generate_divider,
    generate_splitter,
    generate_metrics,
    generate_progress,
    generate_techstack,
    generate_timeline,
    generate_social,
    generate_starchart,
    generate_profile_card,
    generate_filetree,
    generate_features,
    generate_flow,
    generate_benchmark,
    generate_comparison,
    generate_repocard,
    generate_langs,
    generate_github_stats,
    generate_heatmap,
    generate_mockup,
    generate_navbar,
    generate_badges,
    generate_steps,
    validate_svg,
)

OUT_DIR = os.path.join(REPO_ROOT, "docs", "assets")

THEME_SPECS = {
    "cyberpunk": ("pixel", "cyberpunk"),
    "tactical": ("pixel", "tactical"),
    "tokyo": ("pixel", "tokyo"),
    "modern": ("modern", "modern-clean"),
    "sketch": ("sketch", "rough-doodle"),
}

THEME_TITLES = {
    "cyberpunk": ("README-KIT CORE", "Hardware-Inspired SVG Instrumentation for GitHub"),
    "tactical": ("TACTICAL HUD CORE", "Mil-Spec Vector Telemetry & Deterministic SVGs"),
    "tokyo": ("TOKYO MINIMAL", "Swiss Grid Precision Vector Instrumentation"),
    "modern": ("MODERN CLEAN RUNTIME", "Ultra-Minimalist Vector Engineering for GitHub"),
    "sketch": ("HAND-DRAWN ARCHITECTURE", "Excalidraw & Rough Vector Instrumentation"),
}

METRICS_CARDS = [
    {"label": "BLOCKS", "value": "29", "delta": "Tier 1+2", "trend": "up"},
    {"label": "RENDER", "value": "38ms", "delta": "Stdlib", "trend": "neutral"},
    {"label": "TESTS", "value": "100%", "delta": "240+ pass", "trend": "up"},
    {"label": "CAMO", "value": "IMMUNE", "delta": "Hashed", "trend": "up"},
]

TIMELINE_ITEMS = [
    {"title": "v1.0 GENESIS", "date": "2024-Q1", "status": "COMPLETED", "desc": "Initial pixel geometry & 3D font engine"},
    {"title": "v5.0 ORTHOGONAL", "date": "2026-Q1", "status": "COMPLETED", "desc": "Decoupled Style / Theme / Preset layers"},
    {"title": "v7.2 TIER 1 & 2", "date": "2026-Q4", "status": "ACTIVE", "desc": "29 blocks across 5 themes + WASM Studio"},
]


def build_generators():
    return {
        "header": lambda s, t, m, tk: generate_header(
            style=s, theme=t, mode=m,
            title=THEME_TITLES[tk][0],
            subtitle=THEME_TITLES[tk][1],
            tag="V7.2 // ONLINE",
            spec1="ENGINE: PYTHON STDLIB",
            spec2="BLOCKS: 29 TYPES",
            spec3="THEMES: 3 STYLES / 5 THEMES",
        ),
        "header_compact": lambda s, t, m, tk: generate_header(
            style=s, theme=t, mode=m,
            title="STORAGE MODULE",
            subtitle="Compact low-profile subsystem banner",
            tag="MODULE_OK",
            compact=True,
        ),
        "profile": lambda s, t, m, tk: generate_profile_card(
            style=s, theme=t, mode=m,
            name="ALEX DEVELOPER",
            role="SYSTEMS & CLOUD ARCHITECT",
            bio="Engineering deterministic SVG instruments and resilient developer runtimes.",
            status="AVAILABLE // VERIFIED",
            location="REMOTE // UTC+3",
            badge="LVL_99",
        ),
        "social": lambda s, t, m, tk: generate_social(
            style=s, theme=t, mode=m,
            title="README-KIT",
            subtitle="Deterministic SVG Instrumentation & Web Studio",
            repo="Kazinagg/readme-kit",
            tags=["PYTHON", "SVG", "HUD", "WASM"],
        ),
        "window": lambda s, t, m, tk: generate_frame(
            style=s, theme=t, mode=m,
            frame_type="top",
            title="ARCHITECTURE // PIPELINE_MATRIX",
            tag="[OPEN_HUD]",
        ),
        "terminal": lambda s, t, m, tk: generate_frame(
            style=s, theme=t, mode=m,
            frame_type="top",
            title="╔═ DIAGNOSTIC TRACE LOGS // RUNTIME.SYS",
            tag="[TERMINAL]",
        ),
        "frame": lambda s, t, m, tk: generate_frame(
            style=s, theme=t, mode=m,
            frame_type="bottom",
            title="SYSTEM.CORE",
            tag="[CLOSE_CAP]",
        ),
        "footer": lambda s, t, m, tk: generate_footer(
            style=s, theme=t, mode=m,
            status="SESSION NOMINAL // ALL SYSTEMS GREEN",
            nav_text="RETURN TO TOP",
            sub_text="README-KIT v7.2.0",
        ),
        "metrics": lambda s, t, m, tk: generate_metrics(
            cards=METRICS_CARDS,
            style=s, theme=t, mode=m,
        ),
        "starchart": lambda s, t, m, tk: generate_starchart(
            style=s, theme=t, mode=m,
            repo="Kazinagg/readme-kit",
            title="STAR GROWTH TRAJECTORY",
            points="12,45,120,380,820,1450",
            current="1,450",
            delta="+142% past 6m",
        ),
        "progress": lambda s, t, m, tk: generate_progress(
            value=100,
            label="V7.2 TIER 1 & 2 COMPLETE",
            sub="All 29 blocks, 5 themes & Pyodide Studio ready",
            style=s, theme=t, mode=m,
        ),
        "techstack": lambda s, t, m, tk: generate_techstack(
            items=["python", "rust", "docker", "git", "fastapi"],
            columns=5,
            style=s, theme=t, mode=m,
        ),
        "timeline": lambda s, t, m, tk: generate_timeline(
            items=TIMELINE_ITEMS,
            style=s, theme=t, mode=m,
        ),
        "quote": lambda s, t, m, tk: generate_callout(
            style=s, theme=t, mode=m,
            callout_type="note",
            title="ARCHITECTURAL QUOTE SPECIFICATION",
            subtitle="Dockable blockquote header that flows directly into live GitHub Markdown.",
            is_quote=True,
        ),
        "callout_note": lambda s, t, m, tk: generate_callout(
            style=s, theme=t, mode=m,
            callout_type="note",
            title="CAMO PROXY IMMUNITY SPECIFICATION",
            subtitle="Content-hashed asset URLs ensure GitHub Camo never serves stale SVGs.",
        ),
        "callout_warning": lambda s, t, m, tk: generate_callout(
            style=s, theme=t, mode=m,
            callout_type="warning",
            title="EXTERNAL API DEPENDENCY WARNING",
            subtitle="Dynamic remote badge services suffer rate-limits. Standalone SVGs do not.",
        ),
        "callout_critical": lambda s, t, m, tk: generate_callout(
            style=s, theme=t, mode=m,
            callout_type="critical",
            title="CRITICAL DEPRECATION NOTICE",
            subtitle="Unhashed remote image links can stall behind CDN proxy caches.",
        ),
        "callout_success": lambda s, t, m, tk: generate_callout(
            style=s, theme=t, mode=m,
            callout_type="success",
            title="DUAL THEME COMPLIANCE CERTIFIED",
            subtitle="Single SVG adapts automatically to prefers-color-scheme: dark and light.",
        ),
        "divider": lambda s, t, m, tk: generate_divider(
            style=s, theme=t, mode=m,
        ),
        "splitter": lambda s, t, m, tk: generate_splitter(
            style=s, theme=t, mode=m,
            label="CORE ENGINE // BENCHMARK READOUT",
        ),
        "chip": lambda s, t, m, tk: generate_chip(
            style=s, theme=t, mode=m,
            chip_type="decay",
            text="1,980 STARS",
            decay_dir="right",
        ),
        # Tier-1 Blocks
        "filetree": lambda s, t, m, tk: generate_filetree(
            text="readme-kit/\n├── generator/        # Core SVG engine\n│   ├── components/   # 29 block renderers\n│   └── compiler.py   # Directive compiler *\n├── tests/            # 240+ automated tests\n└── README.md",
            title="PROJECT STRUCTURE", style=s, theme=t, mode=m,
        ),
        "features": lambda s, t, m, tk: generate_features(
            items=[
                {"icon": "zap", "title": "Incremental Builds", "desc": "SHA-256 cache skips unchanged SVGs.", "badge": "FAST"},
                {"icon": "shield", "title": "Zero Dependencies", "desc": "Pure Python stdlib runtime.", "highlight": True},
                {"icon": "layers", "title": "3 Styles x 5 Themes", "desc": "Pixel, Modern & Sketch native."},
                {"icon": "globe", "title": "Auto Dark / Light", "desc": "Single SVG with embedded media queries.", "span": 2, "badge": "AUTO"},
                {"icon": "rocket", "title": "CLI, Studio & MCP", "desc": "Ship anywhere with zero config."},
            ],
            columns=3, title="WHY READMEKIT", subtitle="BENTO GRID", style=s, theme=t, mode=m,
        ),
        "flow": lambda s, t, m, tk: generate_flow(
            layout="pipeline", title="BUILD PIPELINE", style=s, theme=t, mode=m,
        ),
        "benchmark": lambda s, t, m, tk: generate_benchmark(
            items=[
                {"label": "ReadmeKit", "value": 0.04, "highlight": True},
                {"label": "Manual SVG", "value": 0.65},
                {"label": "Headless Render", "value": 2.10},
                {"label": "CI Rebuild", "value": 4.80},
            ],
            title="BUILD TIME (COLD)", unit="s", lower_is_better=True, caption="Local benchmark", style=s, theme=t, mode=m,
        ),
        "comparison": lambda s, t, m, tk: generate_comparison(
            title="HOW WE COMPARE", style=s, theme=t, mode=m,
        ),
        "repocard": lambda s, t, m, tk: generate_repocard(
            columns=2, style=s, theme=t, mode=m,
        ),
        # Tier-2 Blocks
        "langs": lambda s, t, m, tk: generate_langs(
            items="Python:64.2,TypeScript:21.5,CSS:8.8,HTML:5.5",
            title="LANGUAGES", subtitle="Kazinagg/readme-kit", style=s, theme=t, mode=m,
        ),
        "github-stats": lambda s, t, m, tk: generate_github_stats(
            username="Kazinagg", title="GITHUB STATS", style=s, theme=t, mode=m,
        ),
        "heatmap": lambda s, t, m, tk: generate_heatmap(
            username="Kazinagg", title="CONTRIBUTION HEATMAP", weeks=26, style=s, theme=t, mode=m,
        ),
        "mockup": lambda s, t, m, tk: generate_mockup(
            mockup_type="browser", url="https://readme-kit.dev", caption="Live Studio Preview",
            part="full", style=s, theme=t, mode=m,
        ),
        "navbar": lambda s, t, m, tk: generate_navbar(
            items="Overview*:#overview,Install:#install,Docs:https://example.com,FAQ:#faq",
            style=s, theme=t, mode=m,
        ),
        "badges": lambda s, t, m, tk: generate_badges(
            repo="Kazinagg/readme-kit", items="stars,forks,version,license,docs:ready",
            style=s, theme=t, mode=m,
        ),
        "steps": lambda s, t, m, tk: generate_steps(
            layout="horizontal", title="QUICK START", style=s, theme=t, mode=m,
        ),
    }


def generate_all(clean_orphans: bool = True) -> dict:
    os.makedirs(OUT_DIR, exist_ok=True)
    gens = build_generators()
    generated_files = set()

    for comp_key, fn in gens.items():
        for theme_key, (style, theme) in THEME_SPECS.items():
            for mode, suffix in (("dark", ""), ("light", "-light")):
                filename = f"{comp_key}-{theme_key}{suffix}.svg"
                svg = fn(style, theme, mode, theme_key)
                validate_svg(svg)
                out_path = os.path.join(OUT_DIR, filename)
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(svg)
                generated_files.add(filename)

    removed = []
    if clean_orphans:
        for fn in os.listdir(OUT_DIR):
            if fn.endswith(".svg") and fn not in generated_files:
                os.remove(os.path.join(OUT_DIR, fn))
                removed.append(fn)

    return {"generated": len(generated_files), "removed": len(removed)}


if __name__ == "__main__":
    stats = generate_all(clean_orphans=True)
    print(f"[OK] Generated {stats['generated']} validated SVGs into {OUT_DIR} (removed {stats['removed']} stale orphans).")
