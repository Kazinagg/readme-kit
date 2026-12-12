"""
In-memory WebAssembly / Pyodide Request Bridge for ReadmeKit Online Studio.
Allows running the full Python Studio backend (SVG engine, Theme Creator,
MarkdownCompiler, block editing, and ZIP export) directly inside a browser
Web Worker on GitHub Pages with zero server infrastructure.
"""

import base64
import io
import json
import os
import re
import tempfile
import urllib.parse
import zipfile
from typing import Any, Dict, Optional

from generator.compiler import MarkdownCompiler
from generator.studio.handlers import (
    apply_global_theme_to_content,
    extract_template_blocks,
    handle_presets_list,
    handle_render_request,
    handle_theme_generate,
    handle_theme_save,
    handle_themes_list,
    render_preview_html,
)
from generator.studio.server import _extract_media_block


class _MemoryResponseHandler:
    """Minimal HTTP handler shim so existing Studio handlers run in-memory."""

    def __init__(self) -> None:
        self.status_code: int = 200
        self.headers: Dict[str, str] = {}
        self.wfile = io.BytesIO()

    def send_response(self, code: int, message: Optional[str] = None) -> None:
        self.status_code = code

    def send_header(self, key: str, value: str) -> None:
        self.headers[key.lower()] = value

    def end_headers(self) -> None:
        pass

    def send_error(self, code: int, message: str = "Error") -> None:
        self.status_code = code
        self.headers["content-type"] = "text/plain; charset=utf-8"
        self.wfile = io.BytesIO(str(message).encode("utf-8"))

    def to_dict(self) -> Dict[str, Any]:
        ctype = self.headers.get("content-type", "application/json; charset=utf-8")
        raw = self.wfile.getvalue()
        is_binary = ctype.startswith("application/zip") or ctype.startswith("application/octet-stream")
        if is_binary:
            return {
                "status": self.status_code,
                "content_type": ctype,
                "body": base64.b64encode(raw).decode("ascii"),
                "is_base64": True,
            }
        return {
            "status": self.status_code,
            "content_type": ctype,
            "body": raw.decode("utf-8", errors="replace"),
            "is_base64": False,
        }


DEFAULT_PLAYGROUND_TEMPLATE = """<!-- readme-kit:header style="pixel" theme="cyberpunk" title="MY-AWESOME-PROJECT" subtitle="Deterministic SVG Instrumentation & Zero-Dep Toolkit" tag="[V5.2]" spec1="RUNTIME: PYTHON STDLIB" spec2="THEMES: PIXEL / MODERN / SKETCH" spec3="CACHE: CAMO IMMUNE" -->

<!-- readme-kit:metrics style="pixel" theme="cyberpunk" items="BUILD: PASSING | LATENCY: <40ms | DEPS: ZERO | MODES: DARK + LIGHT" -->

<!-- readme-kit:window style="pixel" theme="cyberpunk" title="CORE // QUICKSTART" tag="[PLAYGROUND]" -->

Welcome to **ReadmeKit Online Studio** running 100% locally in your browser via **Python WebAssembly (Pyodide)**!

- Click any block above or below to customize its text, geometry, and colors.
- Drag new blocks from the **Catalog** on the left or switch between **Pixel / Modern / Sketch** in the toolbar.
- Use **Export ZIP** in the top bar to download your compiled `README.md`, template, and all standalone SVGs.

<!-- /readme-kit:window -->

<!-- readme-kit:callout style="pixel" theme="cyberpunk" type="tip" title="PRO TIP: LIVE THEME SWITCHING" subtitle="Use STYLE, THEME, and COLOR controls above, then click SOFT APPLY or FORCE ALL." -->

<!-- readme-kit:timeline style="pixel" theme="cyberpunk" -->
- title="PHASE 1: DESIGN" date="2026-Q1" status="COMPLETED" desc="Define components and adaptive dark/light tokens"
- title="PHASE 2: BUILD" date="2026-Q2" status="ACTIVE" desc="Compile markdown templates into deterministic SVGs"
- title="PHASE 3: SHIP" date="2026-Q3" status="PLANNED" desc="Publish README with GitHub Actions auto-sync"
<!-- /readme-kit:timeline -->

<!-- readme-kit:footer style="pixel" theme="cyberpunk" status="SESSION NOMINAL // WEB ASSEMBLY ENGINE" nav="RETURN TO TOP" sub="BUILT WITH READMEKIT v5.2.0" -->
"""


def _apply_svg_theme_mode(svg_data: str, preview_theme: str) -> str:
    """Applies forced dark/light preview overrides to adaptive auto-mode SVGs."""
    if preview_theme == "light":
        _, svg_data = _extract_media_block(svg_data, r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)")
    elif preview_theme == "dark":
        dark_content, svg_no_dark = _extract_media_block(svg_data, r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)")
        if dark_content:
            m_dark = re.search(r":root\s*\{([\s\S]*?)\}", dark_content)
            if m_dark:
                dark_vars = m_dark.group(1)
                svg_data = re.sub(r":root\s*\{[\s\S]*?\}", f":root {{{dark_vars}}}", svg_no_dark, count=1)
            else:
                svg_data = svg_no_dark
    return svg_data


class WebStudioSession:
    """Stateful in-memory session powering ReadmeKit Online Studio."""

    def __init__(self, work_dir: Optional[str] = None, templates_root: Optional[str] = None) -> None:
        self.work_dir = work_dir or tempfile.mkdtemp(prefix="readmekit_web_")
        self.assets_dir = os.path.join(self.work_dir, "assets", "generated")
        os.makedirs(self.assets_dir, exist_ok=True)

        if templates_root is None:
            pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            templates_root = os.path.join(pkg_dir, "templates")

        self.templates: Dict[str, str] = {
            "README.template.md": DEFAULT_PLAYGROUND_TEMPLATE,
        }
        if templates_root and os.path.isdir(templates_root):
            for root, _, files in os.walk(templates_root):
                for fn in sorted(files):
                    if fn.endswith(".template.md"):
                        full = os.path.join(root, fn)
                        rel = os.path.relpath(full, templates_root).replace("\\", "/")
                        key = f"templates/{rel}"
                        try:
                            with open(full, "r", encoding="utf-8") as f:
                                self.templates[key] = f.read()
                        except OSError:
                            pass

        self.active_template = "README.template.md"
        self._sync_active_to_disk()

    @property
    def active_file_path(self) -> str:
        safe_name = self.active_template.replace("/", "__")
        return os.path.join(self.work_dir, safe_name)

    def _sync_active_to_disk(self) -> str:
        path = self.active_file_path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.templates.get(self.active_template, ""))
        return path

    def _inline_preview_svgs(self, html: str, preview_theme: str) -> str:
        """Replaces local SVG asset URLs in preview HTML with base64 data URIs."""
        def repl(m):
            prefix, raw_src, suffix = m.group(1), m.group(2), m.group(3)
            clean_src = raw_src.split("?")[0].split("#")[0]
            if not clean_src.lower().endswith(".svg") or clean_src.startswith(("http://", "https://", "data:")):
                return m.group(0)
            candidates = [
                clean_src,
                os.path.join(self.work_dir, clean_src),
                os.path.join(self.assets_dir, os.path.basename(clean_src)),
            ]
            for cand in candidates:
                if os.path.isfile(cand):
                    try:
                        with open(cand, "r", encoding="utf-8", errors="replace") as f:
                            svg_text = _apply_svg_theme_mode(f.read(), preview_theme)
                        b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
                        return f"{prefix}data:image/svg+xml;base64,{b64}{suffix}"
                    except OSError:
                        pass
            return m.group(0)

        return re.sub(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', repl, html)

    def _json_response(self, data: Any, status: int = 200) -> Dict[str, Any]:
        return {
            "status": status,
            "content_type": "application/json; charset=utf-8",
            "body": json.dumps(data),
            "is_base64": False,
        }

    def _text_response(self, text: str, content_type: str = "text/plain; charset=utf-8", status: int = 200) -> Dict[str, Any]:
        return {
            "status": status,
            "content_type": content_type,
            "body": text,
            "is_base64": False,
        }

    def handle_request(self, method: str, url_path: str, body_text: str = "") -> Dict[str, Any]:
        """Dispatches a Studio API request in-memory."""
        parsed = urllib.parse.urlparse(url_path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        method = (method or "GET").upper()

        if method == "GET":
            if path == "/api/render":
                shim = _MemoryResponseHandler()
                handle_render_request(shim, query)
                return shim.to_dict()

            if path == "/api/presets":
                shim = _MemoryResponseHandler()
                handle_presets_list(shim)
                return shim.to_dict()

            if path == "/api/themes":
                shim = _MemoryResponseHandler()
                handle_themes_list(shim)
                return shim.to_dict()

            if path == "/api/templates":
                items = []
                for key in sorted(self.templates.keys(), key=lambda k: (0 if k == "README.template.md" else 1, k)):
                    items.append({
                        "name": key,
                        "path": key,
                        "is_template": True,
                        "is_starter": False,
                        "is_active": key == self.active_template,
                    })
                return self._json_response({
                    "status": "success",
                    "current": self.active_template,
                    "is_starter": False,
                    "templates": items,
                })

            if path == "/api/template/blocks":
                content = self.templates.get(self.active_template, "")
                blocks = extract_template_blocks(content)
                return self._json_response({
                    "status": "success",
                    "filename": self.active_template,
                    "is_starter": False,
                    "raw_content": content,
                    "count": len(blocks),
                    "blocks": blocks,
                })

            if path == "/api/preview":
                req_theme = query.get("theme", ["dark"])[0]
                tpl_path = self._sync_active_to_disk()
                edit_html = render_preview_html(tpl_path, self.assets_dir, preview_theme=req_theme, view_mode=False)
                view_html = render_preview_html(tpl_path, self.assets_dir, preview_theme=req_theme, view_mode=True)
                edit_html = self._inline_preview_svgs(edit_html, req_theme)
                view_html = self._inline_preview_svgs(view_html, req_theme)
                raw = self.templates.get(self.active_template, "")
                return self._json_response({
                    "status": "success",
                    "filename": self.active_template,
                    "lines": len(raw.splitlines()),
                    "bytes": len(raw.encode("utf-8")),
                    "html": edit_html,
                    "view_html": view_html,
                })

            if path == "/api/export/md":
                raw = self.templates.get(self.active_template, "")
                export_assets = os.path.join(self.work_dir, "_export_assets")
                compiler = MarkdownCompiler(assets_dir=export_assets, use_cache=False, bust_cache=True)
                compiled = compiler.compile_string(raw)
                # Normalize asset links cleanly to relative assets/generated/...
                norm_dir = export_assets.replace("\\", "/")
                compiled = compiled.replace(norm_dir, "assets/generated")
                return self._text_response(compiled, "text/markdown; charset=utf-8")

            if path == "/api/export/zip":
                raw = self.templates.get(self.active_template, "")
                export_assets = os.path.join(self.work_dir, "_export_zip_assets")
                if os.path.isdir(export_assets):
                    for fn in os.listdir(export_assets):
                        try:
                            os.remove(os.path.join(export_assets, fn))
                        except OSError:
                            pass
                os.makedirs(export_assets, exist_ok=True)
                compiler = MarkdownCompiler(assets_dir=export_assets, use_cache=False, bust_cache=True)
                compiled = compiler.compile_string(raw)
                norm_dir = export_assets.replace("\\", "/")
                compiled = compiled.replace(norm_dir, "assets/generated")
                # Also rewrite any relative path pointing to _export_zip_assets
                compiled = re.sub(r'[^"\']*?_export_zip_assets/', "assets/generated/", compiled)

                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    zf.writestr("README.template.md", raw)
                    zf.writestr("README.md", compiled)
                    for fn in sorted(os.listdir(export_assets)):
                        if fn.endswith(".svg"):
                            full = os.path.join(export_assets, fn)
                            with open(full, "rb") as f:
                                zf.writestr(f"assets/generated/{fn}", f.read())

                return {
                    "status": 200,
                    "content_type": "application/zip",
                    "body": base64.b64encode(buf.getvalue()).decode("ascii"),
                    "is_base64": True,
                }

            return self._text_response(f"Endpoint not found: {path}", status=404)

        if method == "POST":
            try:
                req = json.loads(body_text) if body_text else {}
            except (json.JSONDecodeError, ValueError) as e:
                return self._text_response(f"Invalid JSON payload: {e}", status=400)

            if path == "/api/recompile":
                self._sync_active_to_disk()
                return self._json_response({"status": "recompiled"})

            if path == "/api/template/switch":
                target = (req.get("path") or req.get("file") or "").strip()
                if target not in self.templates:
                    return self._text_response(f"Template not found: {target}", status=404)
                self.active_template = target
                self._sync_active_to_disk()
                return self._json_response({
                    "status": "switched",
                    "template": self.active_template,
                    "is_starter": False,
                })

            if path == "/api/template/apply_global_theme":
                content = self.templates.get(self.active_template, "")
                self.templates[self.active_template] = apply_global_theme_to_content(content, req)
                self._sync_active_to_disk()
                return self._json_response({"status": "applied"})

            if path == "/api/template/update_block":
                blk_id = int(req.get("id", -1))
                new_raw = req.get("directive_raw", "")
                content = self.templates.get(self.active_template, "")
                blocks = extract_template_blocks(content)
                if blk_id < 0 or blk_id >= len(blocks):
                    return self._text_response(f"Invalid block index: {blk_id}", status=400)
                target = blocks[blk_id]
                self.templates[self.active_template] = content[:target["start"]] + new_raw + content[target["end"]:]
                self._sync_active_to_disk()
                return self._json_response({"status": "updated", "id": blk_id})

            if path == "/api/template/delete_block":
                blk_id = int(req.get("id", -1))
                content = self.templates.get(self.active_template, "")
                blocks = extract_template_blocks(content)
                if blk_id < 0 or blk_id >= len(blocks):
                    return self._text_response(f"Invalid block index: {blk_id}", status=400)
                target = blocks[blk_id]
                start = target["start"]
                end = target["end"]
                if start > 0 and content[start - 1] == "\n":
                    start -= 1
                self.templates[self.active_template] = content[:start] + content[end:]
                self._sync_active_to_disk()
                return self._json_response({"status": "deleted"})

            if path == "/api/template/insert_block":
                after_id = int(req.get("after_id", -1))
                directive_raw = req.get("directive_raw", "").strip()
                if not directive_raw:
                    return self._text_response("Empty directive_raw", status=400)
                content = self.templates.get(self.active_template, "")
                blocks = extract_template_blocks(content)
                if after_id == -1 or not blocks:
                    new_content = f"{directive_raw}\n\n" + content
                elif 0 <= after_id < len(blocks):
                    target = blocks[after_id]
                    ins_pos = target["end"]
                    new_content = content[:ins_pos] + f"\n\n{directive_raw}\n" + content[ins_pos:]
                else:
                    new_content = content.rstrip() + f"\n\n{directive_raw}\n"
                self.templates[self.active_template] = new_content
                self._sync_active_to_disk()
                return self._json_response({"status": "inserted"})

            if path == "/api/template/restore":
                restored = req.get("content")
                if restored is None:
                    return self._text_response("Missing content", status=400)
                self.templates[self.active_template] = restored
                self._sync_active_to_disk()
                return self._json_response({"status": "restored"})

            if path == "/api/themes/generate":
                shim = _MemoryResponseHandler()
                handle_theme_generate(shim, req)
                return shim.to_dict()

            if path == "/api/themes/save":
                shim = _MemoryResponseHandler()
                handle_theme_save(shim, req)
                return shim.to_dict()

            return self._text_response(f"Endpoint not found: {path}", status=404)

        return self._text_response(f"Method not allowed: {method}", status=405)
