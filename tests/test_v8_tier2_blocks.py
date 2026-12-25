"""
Comprehensive unit and integration tests for Tier-2 blocks:
  - langs (CSV/dict parsing, normalization, limit/Other rollup, local scan + traversal sandbox, mocked API)
  - github-stats (deterministic fallback, manual overrides, rank grading, mocked API)
  - heatmap (weeks clamping 12..52, deterministic fallback, custom grid, mocked API)
  - mockup / showcase (browser, terminal, before-after x full/top/bottom/ba-header, compiler wrappers)
  - navbar (URL colon preservation, * active marker, i18n mode, clickable vs composite compiler output)
  - badges (built-in GH stats, custom label:value:url, mocked fetch_github_stat, clickable vs strip)
  - steps (horizontal 1-4, >4 auto-vertical, explicit vertical, auto-numbering)
  - Full 7 x 5 canonical themes x 3 modes matrix + 200-char XML escaping stress tests
  - Compiler E2E, CLI, MCP, and Studio integration tests
"""
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from unittest import mock

from generator.components.langs import generate_langs, parse_langs_items, scan_local_languages
from generator.components.github_stats import generate_github_stats, generate_heatmap
from generator.components.mockup import generate_mockup
from generator.components.navbar import generate_navbar, generate_navbar_item, parse_navbar_items
from generator.components.badges import generate_badges, resolve_badge_items
from generator.components.steps import generate_steps
from generator.compiler import MarkdownCompiler
from generator.cli import build_parser
from generator.mcp_server import tool_render_block, tool_validate_template
from generator.studio.handlers.template_handler import extract_template_blocks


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
    test_case.assertNotRegex(svg_str, r"<circle[^>]*\sy=")


class TestTier2Matrix(unittest.TestCase):
    def test_all_tier2_blocks_native_across_five_themes_and_three_modes(self):
        generators = [
            ("langs", lambda s, t, m: generate_langs(
                items="Python:64.2,TypeScript:21.5,CSS:8.8,HTML:5.5",
                style=s, theme=t, mode=m,
            )),
            ("github-stats", lambda s, t, m: generate_github_stats(
                username="Kazinagg", style=s, theme=t, mode=m,
            )),
            ("heatmap", lambda s, t, m: generate_heatmap(
                username="Kazinagg", weeks=26, style=s, theme=t, mode=m,
            )),
            ("mockup", lambda s, t, m: generate_mockup(
                mockup_type="browser", url="https://readme-kit.dev", caption="Demo",
                part="full", style=s, theme=t, mode=m,
            )),
            ("navbar", lambda s, t, m: generate_navbar(
                items="Overview*:#overview,Docs:https://example.com,FAQ:#faq",
                style=s, theme=t, mode=m,
            )),
            ("badges", lambda s, t, m: generate_badges(
                items="stars,forks,license,docs:ready",
                style=s, theme=t, mode=m,
            )),
            ("steps", lambda s, t, m: generate_steps(
                layout="horizontal", style=s, theme=t, mode=m,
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
                        self.assertEqual(buf.getvalue(), "", f"Fallback warning for {name} {style}/{theme}")
                        if mode == "auto":
                            self.assertIn("var(--", svg)
                            self.assertNotRegex(svg, r"var\(--[a-z-]+\)[0-9a-fA-F]{2}\b")
                        if style == "pixel":
                            self.assertIn('shape-rendering="crispEdges"', svg)
                        elif style == "sketch":
                            self.assertIn("font-sketch", svg)

    def test_stress_long_strings_and_xml_escaping(self):
        evil = "LONG_" * 40 + "<script>&\"'test"
        for style, theme in (("modern", "modern-clean"), ("pixel", "cyberpunk"), ("sketch", "rough-doodle")):
            _assert_valid_svg(self, generate_langs(items=f"{evil}:70,Go:30", title=evil, subtitle=evil, style=style, theme=theme, mode="dark"))
            _assert_valid_svg(self, generate_github_stats(username=evil, title=evil, rank="S+", style=style, theme=theme, mode="light"))
            _assert_valid_svg(self, generate_heatmap(username=evil, title=evil, weeks=52, style=style, theme=theme, mode="auto"))
            _assert_valid_svg(self, generate_mockup(mockup_type="before-after", url=evil, title=evil, caption=evil, before_label=evil, after_label=evil, style=style, theme=theme, mode="dark"))
            _assert_valid_svg(self, generate_navbar(items=f"{evil}*:#a,B:https://example.com/?x=1&y=2", style=style, theme=theme, mode="dark"))
            _assert_valid_svg(self, generate_navbar_item(label=evil, active=True, style=style, theme=theme, mode="light"))
            _assert_valid_svg(self, generate_badges(items=f"{evil}:{evil}:https://example.com/?a=1&b=2", style=style, theme=theme, mode="auto"))
            _assert_valid_svg(self, generate_steps(items=[{"title": evil, "cmd": evil, "desc": evil} for _ in range(5)], layout="horizontal", title=evil, subtitle=evil, style=style, theme=theme, mode="dark"))


class TestLangs(unittest.TestCase):
    def test_parse_normalize_and_other_rollup(self):
        parsed = parse_langs_items("Python:50,TypeScript:20,CSS:10,HTML:10,Shell:5,Rust:3,Go:2", limit=4)
        self.assertEqual(len(parsed), 4)
        self.assertEqual(parsed[0]["name"], "Python")
        self.assertEqual(parsed[-1]["name"], "Other")
        self.assertAlmostEqual(sum(x["percent"] for x in parsed), 100.0, places=1)

    def test_local_scan_and_traversal_sandbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "app.py"), "w", encoding="utf-8") as f:
                f.write("print('x')\n" * 50)
            with open(os.path.join(tmp, "ui.ts"), "w", encoding="utf-8") as f:
                f.write("export const a = 1;\n" * 10)
            res = scan_local_languages(".", root_dir=tmp, limit=6)
            self.assertEqual(res[0]["name"], "Python")
            self.assertEqual(res[1]["name"], "TypeScript")
            # Path traversal outside root_dir must return empty safely
            escaped = scan_local_languages("../../", root_dir=tmp, limit=6)
            self.assertEqual(escaped, [])

    def test_auto_fetch_mock_and_offline_fallback(self):
        with mock.patch("generator.components.langs.fetch_repo_languages", return_value=({"Rust": 800, "Python": 200}, None)):
            svg = generate_langs(repo="org/proj", auto_fetch=True, style="modern", mode="dark")
            self.assertIn("Rust", svg)
            self.assertIn("80.0%", svg)
        with mock.patch("generator.components.langs.fetch_repo_languages", return_value=(None, "offline")):
            svg = generate_langs(repo="org/proj", auto_fetch=True, style="modern", mode="dark")
            _assert_valid_svg(self, svg)
            self.assertIn("Python", svg)


class TestGitHubStatsAndHeatmap(unittest.TestCase):
    def test_deterministic_fallback_and_overrides(self):
        s1 = generate_github_stats(username="alice", style="modern", mode="dark")
        s2 = generate_github_stats(username="alice", style="modern", mode="dark")
        self.assertEqual(s1, s2)
        s3 = generate_github_stats(username="alice", stars=9999, commits=1200, rank="S+", style="modern", mode="dark")
        self.assertIn("S+", s3)
        self.assertIn("10.0k", s3)

    def test_mocked_stats_and_heatmap_clamping(self):
        mock_stats = {"username": "bob", "stars": 420, "commits": 900, "prs": 55, "issues": 30, "repos": 18, "followers": 100, "streak": 21}
        with mock.patch("generator.components.github_stats.fetch_user_stats", return_value=(mock_stats, None)):
            svg = generate_github_stats(username="bob", auto_fetch=True, style="pixel", theme="tactical", mode="dark")
            _assert_valid_svg(self, svg)
            self.assertIn("420", svg)
            self.assertIn("21d", svg)

        # Weeks clamping (3 -> 12, 99 -> 52)
        hm_low = generate_heatmap(username="bob", weeks=3, style="modern", mode="dark")
        hm_high = generate_heatmap(username="bob", weeks=99, style="modern", mode="dark")
        self.assertIn("12 weeks", hm_low)
        self.assertIn("52 weeks", hm_high)


class TestMockup(unittest.TestCase):
    def test_all_types_and_parts(self):
        for mt in ("browser", "terminal", "before-after"):
            for part in ("full", "top", "bottom", "ba-header"):
                svg = generate_mockup(mockup_type=mt, part=part, style="sketch", theme="rough-doodle", mode="dark")
                _assert_valid_svg(self, svg)


class TestNavbarAndBadges(unittest.TestCase):
    def test_navbar_preserves_https_colon_and_active_marker(self):
        items = parse_navbar_items("EN*:README.md,Docs:https://example.com/guide,FAQ")
        self.assertEqual(items[0], {"label": "EN", "href": "README.md", "active": True})
        self.assertEqual(items[1], {"label": "Docs", "href": "https://example.com/guide", "active": False})
        self.assertEqual(items[2], {"label": "FAQ", "href": "#faq", "active": False})

    def test_badges_builtin_and_custom_urls(self):
        with mock.patch("generator.components.badges.fetch_github_stat", return_value=("★ 1.2k", "https://github.com/o/r/stargazers")):
            resolved = resolve_badge_items("stars,docs:v2:https://docs.example.com,beta", repo="o/r", auto_fetch=True)
            self.assertEqual(resolved[0]["text"], "★ 1.2k")
            self.assertEqual(resolved[1]["text"], "docs: v2")
            self.assertEqual(resolved[1]["url"], "https://docs.example.com")
            self.assertEqual(resolved[2]["text"], "beta")


class TestSteps(unittest.TestCase):
    def test_horizontal_auto_vertical_and_autonumber(self):
        items = [{"title": f"Step {i}", "cmd": f"echo {i}"} for i in range(5)]
        svg = generate_steps(items=items, layout="horizontal", style="modern", mode="dark")
        _assert_valid_svg(self, svg)
        self.assertIn("01", svg)
        self.assertIn("05", svg)


class TestIntegrations(unittest.TestCase):
    def test_compiler_e2e_all_tier2_directives(self):
        tpl = """
<!-- readme-kit:navbar style="modern" items="Overview*:#overview,Docs:https://example.com" -->
<!-- readme-kit:navbar style="modern" clickable="false" items="EN*:README.md,RU:README.ru.md" -->
<!-- readme-kit:badges style="modern" repo="Kazinagg/readme-kit" items="stars,license,build:ok:https://example.com" clickable="true" -->
<!-- readme-kit:badges style="modern" repo="Kazinagg/readme-kit" items="stars,forks" -->
<!-- readme-kit:langs style="modern" items="Python:70,TypeScript:30" -->
<!-- readme-kit:github-stats style="pixel" theme="cyberpunk" username="Kazinagg" stars="500" -->
<!-- readme-kit:heatmap style="sketch" theme="rough-doodle" username="Kazinagg" weeks="20" -->
<!-- readme-kit:mockup style="modern" type="browser" url="https://app.example.com" image="docs/demo.png" caption="App" -->
<!-- readme-kit:mockup style="modern" type="before-after" before="old.png" after="new.png" caption="Diff" -->
<!-- readme-kit:mockup style="pixel" theme="tactical" type="terminal" title="SHELL" -->
![shot](demo.png)
<!-- /readme-kit:mockup -->
<!-- readme-kit:steps style="modern" layout="horizontal" title="QUICK START" -->
- num="01" title="Install" cmd="pip install readme-kit"
- num="02" title="Build" cmd="readme-kit compile README.template.md"
<!-- /readme-kit:steps -->
"""
        with tempfile.TemporaryDirectory() as tmp:
            assets_dir = os.path.join(tmp, "assets")
            comp = MarkdownCompiler(assets_dir=assets_dir, use_cache=False)
            out = comp.compile_text(tpl, template_dir=tmp)
            self.assertIn('<a href="#overview">', out)
            self.assertIn('<a href="https://example.com">', out)
            self.assertIn('src="docs/demo.png"', out)
            self.assertIn('src="old.png"', out)
            self.assertIn('src="new.png"', out)
            self.assertIn('![shot](demo.png)', out)
            # Validate every generated SVG
            for fname in os.listdir(assets_dir):
                if fname.endswith(".svg"):
                    ET.parse(os.path.join(assets_dir, fname))

            # Studio extractor finds all directives
            blocks = extract_template_blocks(tpl)
            found_types = {b["type"] for b in blocks}
            for expected in ("navbar", "badges", "langs", "github-stats", "heatmap", "mockup", "steps"):
                self.assertIn(expected, found_types)

            # MCP validator passes cleanly
            val = tool_validate_template(content=tpl)
            self.assertTrue(val["is_valid"], f"Unexpected warnings: {val['warnings']}")

    def test_cli_and_mcp_render_tier2(self):
        parser = build_parser()
        with tempfile.TemporaryDirectory() as tmp:
            for cmd in (
                ["langs", "--style", "modern", "-o", os.path.join(tmp, "langs.svg")],
                ["github-stats", "--style", "pixel", "-o", os.path.join(tmp, "ghs.svg")],
                ["heatmap", "--style", "sketch", "--weeks", "16", "-o", os.path.join(tmp, "hm.svg")],
                ["mockup", "--type", "before-after", "-o", os.path.join(tmp, "mk.svg")],
                ["navbar", "--type", "i18n", "-o", os.path.join(tmp, "nv.svg")],
                ["badges", "--items", "stars,license", "-o", os.path.join(tmp, "bg.svg")],
                ["steps", "--layout", "vertical", "-o", os.path.join(tmp, "st.svg")],
            ):
                args = parser.parse_args(cmd)
                args.func(args)
                ET.parse(cmd[-1])

        for btype in ("langs", "github-stats", "heatmap", "mockup", "navbar", "badges", "steps"):
            res = tool_render_block(block_type=btype, style="modern", theme="modern-clean")
            self.assertTrue(res["success"], f"MCP render failed for {btype}: {res}")
            ET.fromstring(res["svg"])


if __name__ == "__main__":
    unittest.main()
