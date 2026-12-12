// ReadmeKit Online Studio Pyodide Web Worker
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
