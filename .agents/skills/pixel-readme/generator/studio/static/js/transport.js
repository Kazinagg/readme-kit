// ReadmeKit Studio Transport Abstraction
// Default mode: Local HTTP Server (fetch against localhost).
// In Web Studio (GitHub Pages), pyodide-transport.js overrides window.STUDIO_TRANSPORT.

(function () {
  if (!window.STUDIO_TRANSPORT) {
    window.STUDIO_TRANSPORT = {
      mode: "http",
      async fetch(url, options) {
        return window.fetch(url, options);
      },
      setRenderImage(imgEl, url) {
        if (imgEl) imgEl.src = url;
      },
      supportsSSE: true,
      supportsGitPush: true,
      supportsDiskSave: true,
      readyPromise: Promise.resolve(),
    };
  }

  window.studioFetch = function (url, options) {
    return window.STUDIO_TRANSPORT.fetch(url, options);
  };

  window.studioSetRenderImage = function (imgEl, url) {
    return window.STUDIO_TRANSPORT.setRenderImage(imgEl, url);
  };
})();
