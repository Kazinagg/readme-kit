// ReadmeKit Online Studio Pyodide Transport (GitHub Pages Zero-Backend Mode)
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
