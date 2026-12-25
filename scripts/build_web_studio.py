"""
Builds the zero-backend Online Studio bundle into docs/studio/ for GitHub Pages.
Packages canonical generator/ Python code + presets + starter templates into
docs/studio/readmekit-core.zip and emits the Pyodide Web Worker + transport layer.
"""

import os
import re
import shutil
import sys
import zipfile

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from generator import __version__
GENERATOR_DIR = os.path.join(REPO_ROOT, "generator")
STUDIO_STATIC_DIR = os.path.join(GENERATOR_DIR, "studio", "static")
OUT_STUDIO_DIR = os.path.join(REPO_ROOT, "docs", "studio")


PYODIDE_WORKER_JS = r"""// ReadmeKit Online Studio Pyodide Web Worker
const PYODIDE_CDN = "https://cdn.jsdelivr.net/pyodide/v0.27.5/full/";
let pyodide = null;
let session = null;
let initPromise = null;

async function bootEngine() {
  if (session) return session;
  if (initPromise) return initPromise;

  initPromise = (async () => {
    self.postMessage({ type: "status", stage: "Downloading Python WASM runtime..." });
    importScripts(PYODIDE_CDN + "pyodide.js");
    pyodide = await loadPyodide({ indexURL: PYODIDE_CDN });

    self.postMessage({ type: "status", stage: "Loading ReadmeKit engine bundle..." });
    const zipResp = await fetch("./readmekit-core.zip", { cache: "no-cache" });
    if (!zipResp.ok) {
      throw new Error("Failed to fetch readmekit-core.zip: " + zipResp.status);
    }
    const zipBuf = await zipResp.arrayBuffer();
    pyodide.unpackArchive(zipBuf, "zip", { extractDir: "/readmekit" });

    self.postMessage({ type: "status", stage: "Initializing SVG engine & themes..." });
    pyodide.runPython(`
import sys
if "/readmekit" not in sys.path:
    sys.path.insert(0, "/readmekit")
from generator.studio.web_bridge import WebStudioSession
_WEB_SESSION = WebStudioSession()
`);
    session = pyodide.globals.get("_WEB_SESSION");
    self.postMessage({ type: "ready" });
    return session;
  })();

  return initPromise;
}

self.onmessage = async (event) => {
  const msg = event.data || {};
  if (msg.type === "init") {
    try {
      await bootEngine();
    } catch (err) {
      self.postMessage({ type: "error", message: String(err) });
    }
    return;
  }

  if (msg.type === "request") {
    const { id, method, url, body } = msg;
    try {
      await bootEngine();
      const pyRes = session.handle_request(method || "GET", url || "/", body || "");
      const resObj = pyRes.toJs({ dict_converter: Object.fromEntries });
      pyRes.destroy();
      self.postMessage({ type: "response", id, response: resObj });
    } catch (err) {
      self.postMessage({
        type: "response",
        id,
        response: {
          status: 500,
          content_type: "text/plain; charset=utf-8",
          body: "Pyodide Worker Error: " + String(err),
          is_base64: false,
        },
      });
    }
  }
};
"""


PYODIDE_TRANSPORT_JS = r"""// ReadmeKit Online Studio Pyodide Transport (GitHub Pages Zero-Backend Mode)
(function () {
  const worker = new Worker("./pyodide-worker.js");
  let reqCounter = 0;
  const pending = new Map();
  const svgCache = new Map();
  const DRAFT_KEY = "readmekit_web_studio_draft_v1";

  let resolveReady, rejectReady;
  const readyPromise = new Promise((res, rej) => {
    resolveReady = res;
    rejectReady = rej;
  });

  function setBootOverlay(stageText, hide = false, isError = false) {
    const overlay = document.getElementById("wasm-boot-overlay");
    const statusEl = document.getElementById("wasm-boot-stage");
    if (statusEl && stageText) {
      statusEl.textContent = stageText;
      if (isError) statusEl.style.color = "#f85149";
    }
    if (overlay && hide) {
      overlay.style.opacity = "0";
      setTimeout(() => { overlay.style.display = "none"; }, 260);
    }
  }

  worker.onmessage = (event) => {
    const msg = event.data || {};
    if (msg.type === "status") {
      setBootOverlay(msg.stage, false);
    } else if (msg.type === "ready") {
      restoreSavedDraft().finally(() => {
        setBootOverlay("Engine ready!", true);
        resolveReady();
      });
    } else if (msg.type === "error") {
      setBootOverlay("Failed to boot Python WASM: " + msg.message, false, true);
      rejectReady(new Error(msg.message));
    } else if (msg.type === "response") {
      const entry = pending.get(msg.id);
      if (entry) {
        pending.delete(msg.id);
        entry.resolve(msg.response);
      }
    }
  };

  worker.onerror = (err) => {
    setBootOverlay("Worker error: " + (err.message || err), false, true);
  };

  function sendRaw(method, url, body) {
    return new Promise((resolve, reject) => {
      const id = ++reqCounter;
      pending.set(id, { resolve, reject });
      worker.postMessage({ type: "request", id, method, url, body: body || "" });
    });
  }

  async function restoreSavedDraft() {
    try {
      const saved = localStorage.getItem(DRAFT_KEY);
      if (saved && saved.trim()) {
        await sendRaw("POST", "/api/template/restore", JSON.stringify({ content: saved }));
      }
    } catch (_) {}
  }

  async function persistCurrentDraft() {
    try {
      const res = await sendRaw("GET", "/api/template/blocks", "");
      if (res && res.status === 200) {
        const parsed = JSON.parse(res.body);
        if (parsed && typeof parsed.raw_content === "string") {
          localStorage.setItem(DRAFT_KEY, parsed.raw_content);
        }
      }
    } catch (_) {}
  }

  function makeFetchResponse(res) {
    const status = res.status || 200;
    const contentType = res.content_type || "text/plain; charset=utf-8";
    let bodyBytes = null;
    if (res.is_base64) {
      const binStr = atob(res.body || "");
      const arr = new Uint8Array(binStr.length);
      for (let i = 0; i < binStr.length; i++) arr[i] = binStr.charCodeAt(i);
      bodyBytes = arr;
    }

    return {
      ok: status >= 200 && status < 300,
      status,
      headers: { get: (k) => (k.toLowerCase() === "content-type" ? contentType : null) },
      async text() {
        return res.body || "";
      },
      async json() {
        return JSON.parse(res.body || "{}");
      },
      async blob() {
        if (bodyBytes) return new Blob([bodyBytes], { type: contentType });
        return new Blob([res.body || ""], { type: contentType });
      },
    };
  }

  window.STUDIO_TRANSPORT = {
    mode: "pyodide",
    supportsSSE: false,
    supportsGitPush: false,
    supportsDiskSave: false,
    readyPromise,

    async fetch(url, options = {}) {
      await readyPromise;
      const method = (options.method || "GET").toUpperCase();
      const body = typeof options.body === "string" ? options.body : "";
      const res = await sendRaw(method, url, body);
      if (method === "POST" && (
        url.startsWith("/api/template/") || url === "/api/recompile"
      )) {
        persistCurrentDraft();
      }
      return makeFetchResponse(res);
    },

    async setRenderImage(imgEl, url) {
      if (!imgEl) return;
      if (svgCache.has(url)) {
        imgEl.src = svgCache.get(url);
        return;
      }
      try {
        await readyPromise;
        const res = await sendRaw("GET", url, "");
        if (res && res.status === 200 && res.body) {
          const dataUrl = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(res.body);
          if (svgCache.size > 150) svgCache.clear();
          svgCache.set(url, dataUrl);
          imgEl.src = dataUrl;
        }
      } catch (err) {
        console.warn("Web render thumb error:", err);
      }
    },
  };

  worker.postMessage({ type: "init" });
})();
"""


BOOT_OVERLAY_HTML = """
  <!-- PYODIDE WASM ENGINE BOOT OVERLAY (WEB STUDIO ONLY) -->
  <div id="wasm-boot-overlay" style="
    position: fixed; inset: 0; z-index: 10000;
    background: rgba(8, 11, 17, 0.92); backdrop-filter: blur(10px);
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
    font-family: 'JetBrains Mono', monospace; color: #f1f5f9; transition: opacity 0.25s ease;
  ">
    <div style="font-size: 16px; font-weight: 700; color: #00e5b0; letter-spacing: 1px;">
      READMEKIT // ONLINE STUDIO (WASM)
    </div>
    <div id="wasm-boot-stage" style="font-size: 12px; color: #94a3b8;">
      Booting Python WebAssembly runtime...
    </div>
    <div style="width: 240px; height: 4px; background: #1e293b; border-radius: 2px; overflow: hidden;">
      <div style="width: 45%; height: 100%; background: #00e5b0; animation: rkWasmPulse 1.4s infinite ease-in-out;"></div>
    </div>
    <style>
      @keyframes rkWasmPulse {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(260%); }
      }
    </style>
  </div>
"""


def build_core_zip(zip_path: str) -> int:
    """Packs pure-Python generator/ package + presets + templates into a compact ZIP."""
    count = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for root, dirs, files in os.walk(GENERATOR_DIR):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "static")]
            for fn in sorted(files):
                if fn.endswith((".pyc", ".pyo", ".pyd")):
                    continue
                if fn in ("mcp_server.py", "make_theme_tests.py"):
                    continue
                full_path = os.path.join(root, fn)
                rel_path = os.path.relpath(full_path, REPO_ROOT).replace("\\", "/")
                zf.write(full_path, rel_path)
                count += 1
    return count


def build_web_studio() -> dict:
    os.makedirs(os.path.join(OUT_STUDIO_DIR, "css"), exist_ok=True)
    os.makedirs(os.path.join(OUT_STUDIO_DIR, "js"), exist_ok=True)

    # 1. Copy shared CSS and JS from canonical Studio static files
    shutil.copy2(
        os.path.join(STUDIO_STATIC_DIR, "css", "studio.css"),
        os.path.join(OUT_STUDIO_DIR, "css", "studio.css"),
    )
    for js_name in ("transport.js", "app.js", "theme_studio.js"):
        shutil.copy2(
            os.path.join(STUDIO_STATIC_DIR, "js", js_name),
            os.path.join(OUT_STUDIO_DIR, "js", js_name),
        )

    # 2. Emit Pyodide worker and transport
    with open(os.path.join(OUT_STUDIO_DIR, "pyodide-worker.js"), "w", encoding="utf-8") as f:
        f.write(PYODIDE_WORKER_JS)
    with open(os.path.join(OUT_STUDIO_DIR, "js", "pyodide-transport.js"), "w", encoding="utf-8") as f:
        f.write(PYODIDE_TRANSPORT_JS)

    # 3. Transform Studio index.html into GitHub Pages Web Studio index.html
    with open(os.path.join(STUDIO_STATIC_DIR, "index.html"), "r", encoding="utf-8") as f:
        html = f.read()

    html = html.replace('href="/static/css/studio.css"', 'href="./css/studio.css"')
    html, title_subs = re.subn(
        r'<title>READMEKIT // REPO & PROFILE STUDIO v[^<]+</title>',
        f'<title>READMEKIT // ONLINE STUDIO v{__version__} (WASM)</title>\n  <link rel="icon" type="image/svg+xml" href="../favicon.svg">',
        html,
        count=1,
    )
    assert title_subs == 1, "Failed to replace Studio <title> with Online Studio title + favicon"
    html = html.replace(
        '<script src="/static/js/transport.js"></script>',
        '<script src="./js/pyodide-transport.js"></script>\n  <script src="./js/transport.js"></script>',
    )
    html = html.replace('src="/static/js/app.js"', 'src="./js/app.js"')
    html = html.replace('src="/static/js/theme_studio.js"', 'src="./js/theme_studio.js"')

    # Add Back to Docs button in brand area + WASM boot overlay right after <body>
    html, badge_subs = re.subn(
        r'<span class="brand-badge">STUDIO v[^<]+</span>',
        f'<span class="brand-badge">WEB STUDIO v{__version__}</span>\n      <a href="../" class="nav-btn" style="margin-left:8px;text-decoration:none;" title="Return to Documentation">&larr; Docs</a>',
        html,
        count=1,
    )
    assert badge_subs == 1, "Failed to replace Studio brand-badge with WEB STUDIO badge + Docs link"
    html = html.replace("<body>", "<body>\n" + BOOT_OVERLAY_HTML, 1)

    with open(os.path.join(OUT_STUDIO_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # 4. Pack generator/ into readmekit-core.zip
    zip_path = os.path.join(OUT_STUDIO_DIR, "readmekit-core.zip")
    file_count = build_core_zip(zip_path)
    zip_kb = round(os.path.getsize(zip_path) / 1024.0, 1)

    return {"out_dir": OUT_STUDIO_DIR, "packed_files": file_count, "zip_kb": zip_kb}


if __name__ == "__main__":
    info = build_web_studio()
    print(f"[OK] Built Online Web Studio in {info['out_dir']} ({info['packed_files']} files packed -> {info['zip_kb']} KB ZIP).")
