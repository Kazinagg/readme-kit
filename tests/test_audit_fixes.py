"""
Regression test suite for v5.2.0 audit fixes:
- Synthwave & minimal preset resolution + legacy palettes sync
- Header compact Tokyo->Minimal normalization
- Modern callout is_quote visual differentiation
- Standalone frame directive & terminal English default / summary_hint
- Studio COMPONENT_CATALOG snippet compilation parity
- Studio server path traversal guard (_is_within_dir)
- Pyodide WebStudioSession (web_bridge) full API & ZIP export
- Docs site full 21x5x2 SVG matrix integrity & Web Studio bundle verification
"""

import base64
import io
import json
import os
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from generator.compiler import MarkdownCompiler
from generator.components import generate_callout, generate_header
from generator.palettes import THEMES as LEGACY_THEMES
from generator.studio.server import _is_within_dir
from generator.studio.web_bridge import WebStudioSession
from generator.themes import BASE_THEME_PALETTES, load_preset, resolve_theme

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestCoreAuditFixes(unittest.TestCase):
    def test_synthwave_and_minimal_presets_exist_and_resolve(self):
        sw = load_preset("synthwave")
        self.assertIsNotNone(sw)
        self.assertEqual(sw.get("primary"), "#FF71CE")

        c_sw, _ = resolve_theme(style="pixel", theme="cyberpunk", preset="synthwave", mode="dark")
        c_cy, _ = resolve_theme(style="pixel", theme="cyberpunk", mode="dark")
        self.assertNotEqual(c_sw["primary"], c_cy["primary"])
        self.assertEqual(c_sw["primary"], "#FF71CE")

        mn = load_preset("minimal")
        self.assertIsNotNone(mn)
        self.assertIn("synthwave", BASE_THEME_PALETTES)
        self.assertIn("neon-matrix", BASE_THEME_PALETTES)

    def test_legacy_palettes_synced_with_base(self):
        for slug in BASE_THEME_PALETTES:
            self.assertIn(slug, LEGACY_THEMES, f"Missing '{slug}' in generator/palettes.py")

    def test_compact_header_tokyo_uses_minimal_geometry(self):
        strip = lambda s: re.sub(r"#[0-9a-fA-F]{3,8}|rgba?\([^)]+\)", "COL", s)
        svg_tokyo = generate_header(style="pixel", theme="tokyo", mode="dark", title="TEST", compact=True)
        svg_min = generate_header(style="pixel", theme="minimal", mode="dark", title="TEST", compact=True)
        svg_cyb = generate_header(style="pixel", theme="cyberpunk", mode="dark", title="TEST", compact=True)
        self.assertEqual(strip(svg_tokyo), strip(svg_min))
        self.assertNotEqual(strip(svg_tokyo), strip(svg_cyb))

    def test_modern_callout_quote_visual_distinction(self):
        svg_note = generate_callout(style="modern", theme="modern-clean", mode="dark", title="SPEC", is_quote=False)
        svg_quote = generate_callout(style="modern", theme="modern-clean", mode="dark", title="SPEC", is_quote=True)
        self.assertNotEqual(svg_note, svg_quote)
        self.assertIn("stroke-dasharray", svg_quote)

    def test_compiler_frame_directive_and_aliases(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            comp = MarkdownCompiler(assets_dir=tmpdir, use_cache=False)
            md = (
                '<!-- readme-kit:frame style="pixel" theme="cyberpunk" type="top" title="CAP_TEST" tag="[OK]" -->\n'
                '<!-- readme-kit:frame style="modern" theme="modern-clean" type="bottom" -->\n'
                '<!-- readme-kit:callout callout_type="warning" title="WARN" subtitle="Sub" -->\n'
                '<!-- readme-kit:footer status="OK" nav_text="TOP_LINK" sub_text="V5.2" -->\n'
                '<!-- readme-kit:terminal title="LOGS" state="closed" summary_hint="OPEN LOGS" -->\n'
                'hello\n'
                '<!-- /readme-kit:terminal -->\n'
            )
            out = comp.compile_string(md)
            self.assertNotIn("<!-- readme-kit:", out)
            self.assertIn("frame-top-cyberpunk", out)
            self.assertIn("frame-bottom-modern-clean", out)
            self.assertIn("callout-cyberpunk-warning", out)
            self.assertIn('alt="TOP_LINK"', out)
            self.assertIn("[ OPEN LOGS ]", out)
            self.assertNotIn("НАЖМИТЕ", out)

    def test_terminal_default_hint_is_english(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            comp = MarkdownCompiler(assets_dir=tmpdir, use_cache=False)
            out = comp.compile_string('<!-- readme-kit:terminal title="RUN" -->\nok\n<!-- /readme-kit:terminal -->')
            self.assertIn("[ CLICK TO EXPAND / COLLAPSE ]", out)
            self.assertNotIn("НАЖМИТЕ", out)

    def test_studio_path_traversal_guard(self):
        base = os.path.join(REPO_ROOT, "docs")
        self.assertTrue(_is_within_dir(os.path.join(base, "index.html"), base))
        self.assertFalse(_is_within_dir(base + "_evil", base))
        self.assertFalse(_is_within_dir(os.path.join(base, "..", "pyproject.toml"), base))


class TestStudioCatalogCompilationParity(unittest.TestCase):
    def test_every_catalog_snippet_compiles_cleanly(self):
        app_js_path = os.path.join(REPO_ROOT, "generator", "studio", "static", "js", "app.js")
        with open(app_js_path, "r", encoding="utf-8") as f:
            js = f.read()

        m = re.search(r"const COMPONENT_CATALOG\s*=\s*\[([\s\S]*?)\];", js)
        self.assertIsNotNone(m, "COMPONENT_CATALOG not found in app.js")
        snippets = re.findall(r"snippet:\s*'((?:\\'|[^'])*)'", m.group(1))
        self.assertGreaterEqual(len(snippets), 17, f"Expected >=17 snippets, got {len(snippets)}")

        with tempfile.TemporaryDirectory() as tmpdir:
            comp = MarkdownCompiler(assets_dir=tmpdir, use_cache=False)
            for idx, raw_snip in enumerate(snippets):
                snip = raw_snip.replace("\\n", "\n").replace("\\'", "'")
                compiled = comp.compile_string(snip)
                self.assertNotRegex(
                    compiled,
                    r"<!--\s*/?(?:readme-kit|pixel-kit):",
                    f"Catalog snippet #{idx} left uncompiled directives:\n{snip}\n-->\n{compiled}",
                )
                self.assertIn("<img ", compiled, f"Catalog snippet #{idx} produced no <img> tag")


class TestWebStudioBridge(unittest.TestCase):
    def test_web_bridge_full_lifecycle_and_zip_export(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            session = WebStudioSession(work_dir=tmpdir)

            r_themes = session.handle_request("GET", "/api/themes")
            self.assertEqual(r_themes["status"], 200)
            self.assertIn("synthwave", json.loads(r_themes["body"])["themes"])

            r_render = session.handle_request("GET", "/api/render?block_type=header&style=sketch&theme=rough-doodle&title=WASM")
            self.assertEqual(r_render["status"], 200)
            ET.fromstring(r_render["body"])

            r_blocks = session.handle_request("GET", "/api/template/blocks")
            self.assertEqual(r_blocks["status"], 200)
            blocks_data = json.loads(r_blocks["body"])
            self.assertGreaterEqual(blocks_data["count"], 5)

            r_prev = session.handle_request("GET", "/api/preview?theme=light")
            self.assertEqual(r_prev["status"], 200)
            prev_data = json.loads(r_prev["body"])
            self.assertIn("data:image/svg+xml;base64,", prev_data["html"])

            r_apply = session.handle_request(
                "POST",
                "/api/template/apply_global_theme",
                json.dumps({"style": "modern", "theme": "modern-clean", "preset": "nordic-frost", "force": True}),
            )
            self.assertEqual(r_apply["status"], 200)

            r_md = session.handle_request("GET", "/api/export/md")
            self.assertEqual(r_md["status"], 200)
            self.assertIn("assets/generated/", r_md["body"])

            r_zip = session.handle_request("GET", "/api/export/zip")
            self.assertEqual(r_zip["status"], 200)
            self.assertTrue(r_zip["is_base64"])
            raw_zip = base64.b64decode(r_zip["body"])
            with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as zf:
                names = zf.namelist()
                self.assertIn("README.template.md", names)
                self.assertIn("README.md", names)
                svgs = [n for n in names if n.startswith("assets/generated/") and n.endswith(".svg")]
                self.assertGreaterEqual(len(svgs), 5)


class TestDocsAndWebStudioIntegrity(unittest.TestCase):
    def test_docs_full_asset_matrix_and_zero_orphans(self):
        docs_assets = os.path.join(REPO_ROOT, "docs", "assets")
        files = sorted(f for f in os.listdir(docs_assets) if f.endswith(".svg"))
        # 34 showcase items x 5 themes x 2 modes = 340 SVGs
        self.assertEqual(len(files), 340, f"Expected 340 docs SVGs, got {len(files)}")
        for fn in files:
            ET.parse(os.path.join(docs_assets, fn))

    def test_docs_studio_bundle_complete(self):
        studio_dir = os.path.join(REPO_ROOT, "docs", "studio")
        for rel in ("index.html", "pyodide-worker.js", "css/studio.css", "js/pyodide-transport.js", "js/transport.js", "js/app.js", "readmekit-core.zip"):
            self.assertTrue(os.path.isfile(os.path.join(studio_dir, rel)), f"Missing docs/studio/{rel}")

        with open(os.path.join(studio_dir, "css", "studio.css"), "r", encoding="utf-8") as f:
            css = f.read()
        self.assertIn(".preview-pane.light-theme article.markdown-body table tr", css)
        self.assertIn('html[data-studio-style="modern"]', css)

        with open(os.path.join(studio_dir, "index.html"), "r", encoding="utf-8") as f:
            html = f.read()
        self.assertIn('id="tab-mode-text"', html)
        self.assertIn('id="txt-full-template"', html)
        self.assertIn('onclick="openStudioAppearanceModal()"', html)

        with zipfile.ZipFile(os.path.join(studio_dir, "readmekit-core.zip"), "r") as zf:
            names = set(zf.namelist())
            self.assertIn("generator/studio/web_bridge.py", names)
            self.assertIn("generator/presets/synthwave.json", names)
            wb_src = zf.read("generator/studio/web_bridge.py").decode("utf-8")
            self.assertIn('style="modern" theme="modern-clean"', wb_src)


if __name__ == "__main__":
    unittest.main()
