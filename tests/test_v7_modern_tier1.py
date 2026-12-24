"""
Comprehensive unit and integration tests for Tier-1 Modern blocks:
  - filetree (manual ASCII/indent, auto-scan, traversal sandbox, max_rows, highlight)
  - features / bento (1-4 cols, span=2 packing, wrapped desc, badges)
  - flow / architecture (pipeline, >5 Z-wrap, animate=False, layers)
  - benchmark (lower/higher is better, compare=second/slowest, sort, speedup badge, zero safety)
  - comparison (2-6 cols, * highlight col, yes/no/partial/text)
  - repocard (manual, offline auto_fetch fallback, clickable compiler output)
  - Compiler end-to-end, Studio template extraction overlap safety, style fallback warnings
  - XML validity across modes (dark/light/auto) x 4 Modern presets + 200-char stress tests
"""
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from unittest import mock

from generator.components.filetree import (
    generate_filetree,
    parse_tree_text,
    scan_directory,
)
from generator.components.features import generate_features
from generator.components.flow import generate_flow
from generator.components.charts import generate_benchmark, generate_comparison
from generator.components.repocard import generate_repocard, resolve_repocard_items
from generator.components.timeline import generate_timeline
from generator.components.social import generate_profile_card
from generator.compiler import MarkdownCompiler
from generator.studio.handlers.template_handler import extract_template_blocks


MODERN_PRESETS = ["slate-dark", "nordic-frost", "linear-violet", "emerald-clean"]
CANONICAL_THEMES = [
    ("pixel", "cyberpunk"),
    ("pixel", "tactical"),
    ("pixel", "minimal"),
    ("modern", "modern-clean"),
    ("sketch", "rough-doodle"),
]
MODES = ["dark", "light", "auto"]


def _assert_valid_svg(test_case, svg_str):
    test_case.assertIsInstance(svg_str, str)
    test_case.assertIn("<svg", svg_str)
    ET.fromstring(svg_str)


class TestTier1ModernMatrix(unittest.TestCase):
    def test_all_blocks_valid_xml_across_presets_and_modes(self):
        generators = [
            ("filetree", lambda p, m: generate_filetree(
                text="app/\n  src/\n    main.py  # entry *\n  README.md",
                style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("features", lambda p, m: generate_features(
                items=[
                    {"icon": "zap", "title": "Fast", "desc": "Sub-second rebuilds.", "badge": "NEW"},
                    {"icon": "shield", "title": "Safe", "desc": "Validated XML output.", "span": 2, "highlight": True},
                ],
                columns=3, title="WHY", style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("flow_pipeline", lambda p, m: generate_flow(
                layout="pipeline", style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("flow_layers", lambda p, m: generate_flow(
                layout="layers", style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("benchmark", lambda p, m: generate_benchmark(
                unit="s", style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("comparison", lambda p, m: generate_comparison(
                style="modern", theme="modern-clean", preset=p, mode=m,
            )),
            ("repocard", lambda p, m: generate_repocard(
                style="modern", theme="modern-clean", preset=p, mode=m,
            )),
        ]
        for preset in MODERN_PRESETS:
            for mode in MODES:
                for name, fn in generators:
                    with self.subTest(block=name, preset=preset, mode=mode):
                        svg = fn(preset, mode)
                        _assert_valid_svg(self, svg)
                        if mode == "auto":
                            self.assertIn("var(--", svg)
                            # Ensure no broken hex alpha concatenation like var(--primary)22
                            self.assertNotRegex(svg, r"var\(--[a-z-]+\)[0-9a-fA-F]{2}\b")

    def test_stress_long_strings_and_xml_escaping(self):
        long_str = "A_VERY_LONG_TOKEN_" * 14 + "<script>&\"'test"
        _assert_valid_svg(self, generate_filetree(
            text=f"{long_str}/\n  {long_str}.py  # {long_str} *",
            title=long_str, style="modern", mode="dark",
        ))
        _assert_valid_svg(self, generate_features(
            items=[{"icon": "rocket", "title": long_str, "desc": long_str, "badge": long_str}],
            title=long_str, subtitle=long_str, style="modern", mode="light",
        ))
        _assert_valid_svg(self, generate_flow(
            items=[{"label": long_str, "sub": long_str, "edge": long_str} for _ in range(3)],
            title=long_str, subtitle=long_str, style="modern", mode="auto",
        ))
        _assert_valid_svg(self, generate_benchmark(
            items=[{"label": long_str, "value": 99999.5, "highlight": True}, {"label": "Other", "value": 120000}],
            title=long_str, unit="ms", caption=long_str, style="modern", mode="dark",
        ))
        _assert_valid_svg(self, generate_comparison(
            columns=[f"{long_str}*", "B", "C", "D", "E", "F"],
            rows=[{"feature": long_str, "values": f"yes,no,partial,{long_str},10,20"}],
            title=long_str, style="modern", mode="dark",
        ))
        _assert_valid_svg(self, generate_repocard(
            items=[{"repo": f"{long_str}/{long_str}", "desc": long_str, "lang": "Python", "stars": "123456", "forks": "9999", "license": long_str}],
            style="modern", mode="dark",
        ))

    def test_all_blocks_native_across_five_canonical_themes_and_modes(self):
        generators = [
            ("filetree", lambda s, t, m: generate_filetree(
                text="app/\n  src/\n    main.py  # entry *\n  README.md",
                style=s, theme=t, mode=m,
            )),
            ("features", lambda s, t, m: generate_features(
                items=[
                    {"icon": "zap", "title": "Fast", "desc": "Sub-second rebuilds.", "badge": "NEW"},
                    {"icon": "shield", "title": "Safe", "desc": "Validated XML output.", "span": 2, "highlight": True},
                ],
                columns=3, title="WHY", style=s, theme=t, mode=m,
            )),
            ("flow_pipeline", lambda s, t, m: generate_flow(
                layout="pipeline", style=s, theme=t, mode=m,
            )),
            ("flow_layers", lambda s, t, m: generate_flow(
                layout="layers", style=s, theme=t, mode=m,
            )),
            ("benchmark", lambda s, t, m: generate_benchmark(
                unit="s", style=s, theme=t, mode=m,
            )),
            ("comparison", lambda s, t, m: generate_comparison(
                style=s, theme=t, mode=m,
            )),
            ("repocard", lambda s, t, m: generate_repocard(
                style=s, theme=t, mode=m,
            )),
        ]
        for style, theme in CANONICAL_THEMES:
            for mode in MODES:
                for name, fn in generators:
                    with self.subTest(block=name, style=style, theme=theme, mode=mode):
                        buf = io.StringIO()
                        with redirect_stderr(buf):
                            svg = fn(style, theme, mode)
                        _assert_valid_svg(self, svg)
                        self.assertEqual(buf.getvalue(), "", f"Unexpected fallback warning for {name} {style}/{theme}")
                        if mode == "auto":
                            self.assertIn("var(--", svg)
                            self.assertNotRegex(svg, r"var\(--[a-z-]+\)[0-9a-fA-F]{2}\b")
                        if style == "pixel":
                            self.assertIn('shape-rendering="crispEdges"', svg)
                        elif style == "sketch":
                            self.assertIn("font-sketch", svg)

    def test_circle_y_attribute_regression(self):
        for svg in (
            generate_timeline(style="modern", theme="modern-clean", mode="dark"),
            generate_profile_card(style="pixel", theme="cyberpunk", mode="dark"),
            generate_profile_card(style="modern", theme="modern-clean", mode="dark"),
        ):
            _assert_valid_svg(self, svg)
            self.assertNotRegex(svg, r"<circle[^>]*\sy=")


class TestFiletree(unittest.TestCase):
    def test_parse_ascii_and_indent_and_comments_and_highlight(self):
        ascii_tree = (
            "proj/\n"
            "├── src/            # source root\n"
            "│   └── app.py      # entry *\n"
            "└── README.md\n"
        )
        res = parse_tree_text(ascii_tree)
        self.assertEqual(res["root"], "proj")
        self.assertEqual(len(res["nodes"]), 3)
        self.assertTrue(res["nodes"][0]["is_dir"])
        self.assertEqual(res["nodes"][0]["comment"], "source root")
        self.assertEqual(res["nodes"][1]["depth"], 1)
        self.assertTrue(res["nodes"][1]["highlight"])
        self.assertEqual(res["nodes"][1]["comment"], "entry")

        indent_tree = "root/\n  sub/\n    a.py\n  b.py\n"
        res2 = parse_tree_text(indent_tree)
        self.assertEqual(res2["root"], "root")
        self.assertEqual([n["depth"] for n in res2["nodes"]], [0, 1, 0])

    def test_max_rows_truncation(self):
        lines = "\n".join(f"file_{i}.py" for i in range(20))
        svg = generate_filetree(text=lines, max_rows=6, style="modern", mode="dark")
        _assert_valid_svg(self, svg)
        self.assertIn("+15 more entries", svg)

    def test_scan_directory_ignores_and_blocks_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "src"))
            os.makedirs(os.path.join(tmp, "node_modules"))
            os.makedirs(os.path.join(tmp, ".git"))
            open(os.path.join(tmp, "src", "main.py"), "w").close()
            open(os.path.join(tmp, "node_modules", "ignored.js"), "w").close()
            open(os.path.join(tmp, "secret.log"), "w").close()

            scanned = scan_directory(tmp, ".", depth=2, ignore="*.log")
            names = {n["name"] for n in scanned["nodes"]}
            self.assertIn("src", names)
            self.assertIn("main.py", names)
            self.assertNotIn("node_modules", names)
            self.assertNotIn(".git", names)
            self.assertNotIn("secret.log", names)

            with self.assertRaises(ValueError):
                scan_directory(tmp, "../../etc")


class TestFeaturesAndFlow(unittest.TestCase):
    def test_features_cols_and_span(self):
        for cols in (1, 2, 3, 4):
            svg = generate_features(
                items=[
                    {"icon": "zap", "title": "One", "desc": "Line one description word wrap test.", "span": 2},
                    {"icon": "lock", "title": "Two", "desc": "Second card.", "badge": "PRO"},
                    {"icon": "box", "title": "Three", "desc": "Third card."},
                ],
                columns=cols,
                style="modern",
                mode="dark",
            )
            _assert_valid_svg(self, svg)

    def test_flow_pipeline_wrap_and_no_animate_and_layers(self):
        nodes6 = [{"label": f"Step {i+1}", "sub": f"sub_{i}", "edge": f"e{i}" if i else ""} for i in range(6)]
        svg_wrap = generate_flow(items=nodes6, layout="pipeline", animate=False, style="modern", mode="dark")
        _assert_valid_svg(self, svg_wrap)
        self.assertNotIn("@keyframes flowDash", svg_wrap)
        self.assertIn("flow-node-5", svg_wrap)

        svg_anim = generate_flow(items=nodes6[:3], layout="pipeline", animate=True, style="modern", mode="dark")
        self.assertIn("@keyframes flowDash", svg_anim)

        svg_layers = generate_flow(
            items=[
                {"layer": "EDGE", "items": "CDN, Gateway, Auth"},
                {"layer": "CORE", "items": "API, Worker, Scheduler", "highlight": True},
                {"layer": "DATA", "items": "Postgres, Redis"},
            ],
            layout="layers",
            style="modern",
            mode="light",
        )
        _assert_valid_svg(self, svg_layers)
        self.assertIn("3 layers", svg_layers)


class TestCharts(unittest.TestCase):
    def test_benchmark_speedup_math_and_sort_and_zero_safety(self):
        items = [
            {"label": "uv", "value": 0.06, "highlight": True},
            {"label": "poetry", "value": 0.99},
            {"label": "pip-sync", "value": 4.63},
        ]
        svg_second = generate_benchmark(items=items, unit="s", lower_is_better=True, compare="second", style="modern")
        _assert_valid_svg(self, svg_second)
        self.assertIn("16.5× faster", svg_second)

        svg_slow = generate_benchmark(items=items, unit="s", lower_is_better=True, compare="slowest", sort="asc", style="modern")
        _assert_valid_svg(self, svg_slow)
        self.assertIn("77.2× faster", svg_slow)

        svg_high = generate_benchmark(
            items=[{"label": "fast", "value": 320, "highlight": True}, {"label": "base", "value": 100}],
            unit=" rps", lower_is_better=False, sort="desc", style="modern",
        )
        _assert_valid_svg(self, svg_high)
        self.assertIn("3.2× higher", svg_high)

        # Zero values must never raise ZeroDivisionError
        svg_zero = generate_benchmark(
            items=[{"label": "a", "value": 0, "highlight": True}, {"label": "b", "value": 0}],
            style="modern",
        )
        _assert_valid_svg(self, svg_zero)

    def test_comparison_columns_and_cells(self):
        svg2 = generate_comparison(
            columns="Us*,Them",
            rows=[
                {"feature": "Speed", "values": "yes,no"},
                {"feature": "Mode", "values": "partial,Custom"},
            ],
            style="modern",
        )
        _assert_valid_svg(self, svg2)
        self.assertIn("Us", svg2)
        self.assertNotIn("Us*", svg2)

        svg6 = generate_comparison(
            columns=["A*", "B", "C", "D", "E", "F"],
            rows=[{"feature": "Feature X", "values": "yes,no,partial,Free,MIT,—"}],
            style="modern",
        )
        _assert_valid_svg(self, svg6)


class TestRepocard(unittest.TestCase):
    def test_repocard_offline_fallback(self):
        with mock.patch("generator.components.repocard.fetch_repo_data", return_value=(None, "Network error")):
            items = resolve_repocard_items(repos="owner/demo,owner/other", auto_fetch=True)
            self.assertEqual(len(items), 2)
            self.assertEqual(items[0]["repo"], "owner/demo")
            svg = generate_repocard(repos="owner/demo,owner/other", auto_fetch=True, style="modern")
            _assert_valid_svg(self, svg)

    def test_repocard_api_hydration_keeps_explicit_overrides(self):
        fake = {
            "description": "From API",
            "language": "Rust",
            "stars": 1650,
            "forks": 142,
            "license": "MIT",
        }
        with mock.patch("generator.components.repocard.fetch_repo_data", return_value=(fake, None)):
            items = resolve_repocard_items(
                items=[{"repo": "acme/tool", "desc": "Custom Desc"}],
                auto_fetch=True,
            )
            self.assertEqual(items[0]["desc"], "Custom Desc")
            self.assertEqual(items[0]["lang"], "Rust")
            self.assertEqual(items[0]["stars"], "1.6k")
            self.assertEqual(items[0]["forks"], "142")


class TestCompilerAndStudio(unittest.TestCase):
    def test_compiler_all_tier1_directives_and_clickable_repocard(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets_dir = os.path.join(tmp, "assets")
            os.makedirs(os.path.join(tmp, "sub"))
            open(os.path.join(tmp, "sub", "hello.py"), "w").close()

            md = """
<!-- readme-kit:filetree style="modern" path="." depth="2" title="SCAN" -->

<!-- readme-kit:filetree style="modern" title="MANUAL" -->
root/
  a.py  # main *
<!-- /readme-kit:filetree -->

<!-- readme-kit:bento style="modern" columns="2" title="FEATURES" -->
- icon="zap" title="Fast" desc="Quick build"
- icon="shield" title="Safe" desc="Valid XML" highlight="true"
<!-- /readme-kit:bento -->

<!-- readme-kit:architecture style="modern" layout="layers" title="STACK" -->
- layer="UI" items="Web, CLI"
- layer="CORE" items="Compiler" highlight="true"
<!-- /readme-kit:architecture -->

<!-- readme-kit:benchmark style="modern" unit="s" -->
- label="fast" value="0.1" highlight="true"
- label="slow" value="1.0"
<!-- /readme-kit:benchmark -->

<!-- readme-kit:comparison style="modern" columns="Us*,Other" -->
- feature="Local" values="yes,no"
<!-- /readme-kit:comparison -->

<!-- readme-kit:repocard style="modern" columns="2" clickable="true" -->
- repo="acme/one" desc="First" lang="Python" stars="12" forks="3"
- repo="acme/two" desc="Second" lang="Go" stars="99" forks="5"
<!-- /readme-kit:repocard -->
"""
            tpl_path = os.path.join(tmp, "README.template.md")
            out_path = os.path.join(tmp, "README.md")
            with open(tpl_path, "w", encoding="utf-8") as f:
                f.write(md)

            compiler = MarkdownCompiler(assets_dir=assets_dir, use_cache=False)
            compiler.compile_file(tpl_path, out_path)
            with open(out_path, "r", encoding="utf-8") as f:
                compiled = f.read()

            self.assertNotIn("readme-kit:", compiled)
            self.assertIn('<a href="https://github.com/acme/one">', compiled)
            self.assertIn('<a href="https://github.com/acme/two">', compiled)
            self.assertIn('width="49%"', compiled)

            # Verify every generated SVG parses cleanly
            svgs = [fn for fn in os.listdir(assets_dir) if fn.endswith(".svg")]
            self.assertGreaterEqual(len(svgs), 8)
            for fn in svgs:
                with open(os.path.join(assets_dir, fn), "r", encoding="utf-8") as f:
                    _assert_valid_svg(self, f.read())

            # Verify Studio template extractor does not double-count container opening tags
            blocks = extract_template_blocks(md)
            types = [b["type"] for b in blocks]
            self.assertEqual(types, ["filetree", "filetree", "bento", "architecture", "benchmark", "comparison", "repocard"])
            self.assertFalse(blocks[0]["is_container"])
            self.assertTrue(blocks[1]["is_container"])
            self.assertTrue(blocks[-1]["is_container"])


if __name__ == "__main__":
    unittest.main()
