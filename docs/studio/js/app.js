// Pixel Readme Kit Studio Core JavaScript
    let renderTimer = null;
    let sseSource = null;
    let debugMode = false;
    let editorMode = 'edit';
    let templateBlocks = [];
    let currentEditingBlockId = null;
    let currentEditingBlockOriginal = null;
    let targetInsertAfterId = -1;
    let isParsingRaw = false;
    let activePreviewTheme = 'dark';
    let initialTemplateSnapshot = null;
    let currentTemplateRawContent = "";
    let textEditorDirty = false;
    let currentTemplateIsStarter = false;
    let lastRenderedSvgText = "";

    const PRESET_COLORS = {
      cyberpunk:        { primary: "#00c8d7", accent: "#a855f7", tertiary: "#ff0055" },
      "neon-matrix":    { primary: "#00ff66", accent: "#79ffe1", tertiary: "#00dd44" },
      matrix:           { primary: "#00ff66", accent: "#79ffe1", tertiary: "#00dd44" },
      synthwave:        { primary: "#ff71ce", accent: "#01cdfe", tertiary: "#05ffa1" },
      amber:            { primary: "#ffb000", accent: "#ffe57f", tertiary: "#ff8800" },
      tactical:         { primary: "#f59e0b", accent: "#ea580c", tertiary: "#ef4444" },
      minimal:          { primary: "#4f8bff", accent: "#a855f7", tertiary: "#06b6d4" },
      tokyo:            { primary: "#7aa2f7", accent: "#7dcfff", tertiary: "#bb9af7" },
      "clean-mono":     { primary: "#e2e8f0", accent: "#94a3b8", tertiary: "#cbd5e1" },
      "slate-dark":     { primary: "#38bdf8", accent: "#818cf8", tertiary: "#06b6d4" },
      "modern-clean":   { primary: "#38bdf8", accent: "#818cf8", tertiary: "#06b6d4" },
      "nordic-frost":   { primary: "#e0f2fe", accent: "#38bdf8", tertiary: "#7dd3fc" },
      "linear-violet":  { primary: "#8b5cf6", accent: "#c084fc", tertiary: "#a855f7" },
      "emerald-clean":  { primary: "#10b981", accent: "#34d399", tertiary: "#059669" },
      "modern-slate":   { primary: "#2dd4bf", accent: "#a78bfa", tertiary: "#f43f5e" },
      "rough-doodle":   { primary: "#4f46e5", accent: "#059669", tertiary: "#d97706" },
      "excali-dark":    { primary: "#a78bfa", accent: "#6ee7b7", tertiary: "#fde047" },
      whiteboard:       { primary: "#38bdf8", accent: "#f87171", tertiary: "#fbbf24" },
      "notebook-graph": { primary: "#f3f4f6", accent: "#facc15", tertiary: "#fb923c" },
      "blueprint-sketch":{ primary: "#f8fafc", accent: "#38bdf8", tertiary: "#7dd3fc" }
    };

    function toggleInspector() {
      const panel = document.getElementById("inspector-panel");
      panel.classList.toggle("collapsed");
      const btn = document.getElementById("btn-toggle-inspector");
      if (panel.classList.contains("collapsed")) {
        btn.classList.remove("active-btn");
      } else {
        btn.classList.add("active-btn");
      }
    }

    function openInspector() {
      const panel = document.getElementById("inspector-panel");
      panel.classList.remove("collapsed");
      document.getElementById("btn-toggle-inspector").classList.add("active-btn");
    }

    function toggleDebugMode() {
      debugMode = !debugMode;
      const box = document.getElementById("live-svg-box");
      const btn = document.getElementById("btn-debug");
      const body = document.body;

      if (debugMode) {
        box.classList.add("debug-active");
        body.classList.add("debug-active");
        btn.classList.add("active-btn");
        btn.style.background = "var(--studio-amber)";
        btn.style.color = "#000";
        btn.style.borderColor = "var(--studio-amber)";
      } else {
        box.classList.remove("debug-active");
        body.classList.remove("debug-active");
        btn.classList.remove("active-btn");
        btn.style.background = "";
        btn.style.color = "";
        btn.style.borderColor = "";
      }
    }

    // --- Global Studio Theme & Appearance Controller (Strictly Studio UI ONLY — never touches README) ---
    let currentStudioThemeMode = "dark";
    let currentStudioUiStyle = "modern";
    let currentStudioUiAccent = "";
    const studioSystemThemeMedia = window.matchMedia("(prefers-color-scheme: light)");

    function applyStudioTheme(isLight) {
      if (isLight) {
        document.documentElement.setAttribute("data-theme", "light");
      } else {
        document.documentElement.setAttribute("data-theme", "dark");
      }
    }

    function applyStudioUiStyle(styleName) {
      const valid = ["modern", "pixel", "sketch"];
      const st = valid.includes(styleName) ? styleName : "modern";
      currentStudioUiStyle = st;
      document.documentElement.setAttribute("data-studio-style", st);
      try { localStorage.setItem("prk_studio_ui_style", st); } catch (_) {}
      ["modern", "pixel", "sketch"].forEach(k => {
        const btn = document.getElementById(`sa-style-${k}`);
        if (btn) btn.classList.toggle("active", k === st);
      });
    }

    function applyStudioUiAccent(hex) {
      const clean = (hex || "").trim();
      currentStudioUiAccent = clean;
      if (/^#[0-9A-Fa-f]{6}$/.test(clean)) {
        document.documentElement.style.setProperty("--studio-accent", clean);
        try { localStorage.setItem("prk_studio_ui_accent", clean); } catch (_) {}
      } else {
        document.documentElement.style.removeProperty("--studio-accent");
        try { localStorage.removeItem("prk_studio_ui_accent"); } catch (_) {}
      }
    }

    function openStudioAppearanceModal() {
      let modal = document.getElementById("studio-appearance-modal");
      if (!modal) {
        modal = document.createElement("div");
        modal.id = "studio-appearance-modal";
        modal.style.cssText = `
          display: none; position: fixed; inset: 0; z-index: 9999;
          background: rgba(15, 23, 42, 0.65); backdrop-filter: blur(6px);
          align-items: center; justify-content: center; padding: 20px;
        `;
        modal.innerHTML = `
          <div style="
            background: var(--studio-elevated); border: 1px solid var(--studio-panel-border);
            border-radius: 10px; width: 100%; max-width: 480px; overflow: hidden;
            box-shadow: 0 20px 48px rgba(0,0,0,0.35); color: var(--studio-text);
            font-family: var(--studio-font-sans);
          ">
            <div style="
              background: var(--studio-surface); border-bottom: 1px solid var(--studio-panel-border);
              padding: 12px 16px; display: flex; justify-content: space-between; align-items: center;
            ">
              <strong style="font-size:13px;">Studio UI Theme (Chrome Only)</strong>
              <button class="nav-btn" onclick="closeStudioAppearanceModal()">Close</button>
            </div>
            <div style="padding: 18px; display: flex; flex-direction: column; gap: 16px;">
              <p style="font-size: 12px; color: var(--studio-text-secondary); margin: 0;">
                Changes only the Studio interface appearance. Your README template and blocks are never modified.
              </p>
              <div>
                <div style="font-size: 11px; font-weight: 600; color: var(--studio-text-muted); margin-bottom: 8px; font-family: var(--studio-font-mono);">STUDIO VISUAL SKIN</div>
                <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;">
                  <button class="nav-btn" id="sa-style-modern" style="justify-content:center;padding:8px;" onclick="applyStudioUiStyle('modern')">Modern (Default)</button>
                  <button class="nav-btn" id="sa-style-pixel" style="justify-content:center;padding:8px;" onclick="applyStudioUiStyle('pixel')">Pixel HUD</button>
                  <button class="nav-btn" id="sa-style-sketch" style="justify-content:center;padding:8px;" onclick="applyStudioUiStyle('sketch')">Sketch Paper</button>
                </div>
              </div>
              <div>
                <div style="font-size: 11px; font-weight: 600; color: var(--studio-text-muted); margin-bottom: 8px; font-family: var(--studio-font-mono);">STUDIO COLOR MODE</div>
                <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;">
                  <button class="nav-btn" id="sa-mode-auto" style="justify-content:center;padding:7px;" onclick="setStudioTheme('auto'); syncStudioAppearanceModal();">Auto (OS)</button>
                  <button class="nav-btn" id="sa-mode-dark" style="justify-content:center;padding:7px;" onclick="setStudioTheme('dark'); syncStudioAppearanceModal();">Dark</button>
                  <button class="nav-btn" id="sa-mode-light" style="justify-content:center;padding:7px;" onclick="setStudioTheme('light'); syncStudioAppearanceModal();">Light</button>
                </div>
              </div>
              <div>
                <div style="font-size: 11px; font-weight: 600; color: var(--studio-text-muted); margin-bottom: 8px; font-family: var(--studio-font-mono);">STUDIO ACCENT COLOR</div>
                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                  <button class="nav-btn" style="padding:4px 8px;" onclick="applyStudioUiAccent('#3b82f6'); syncStudioAppearanceModal();">Blue</button>
                  <button class="nav-btn" style="padding:4px 8px;" onclick="applyStudioUiAccent('#0d9488'); syncStudioAppearanceModal();">Teal</button>
                  <button class="nav-btn" style="padding:4px 8px;" onclick="applyStudioUiAccent('#6366f1'); syncStudioAppearanceModal();">Indigo</button>
                  <button class="nav-btn" style="padding:4px 8px;" onclick="applyStudioUiAccent('#64748b'); syncStudioAppearanceModal();">Slate</button>
                  <input type="color" id="sa-accent-picker" value="#3b82f6" oninput="applyStudioUiAccent(this.value)" style="width:30px;height:26px;border:none;cursor:pointer;background:transparent;">
                  <button class="nav-btn" style="margin-left:auto;" onclick="applyStudioUiStyle('modern'); applyStudioUiAccent(''); syncStudioAppearanceModal();">Reset</button>
                </div>
              </div>
            </div>
          </div>
        `;
        modal.addEventListener("click", (e) => {
          if (e.target === modal) closeStudioAppearanceModal();
        });
        document.body.appendChild(modal);
      }
      modal.style.display = "flex";
      syncStudioAppearanceModal();
    }

    function syncStudioAppearanceModal() {
      ["modern", "pixel", "sketch"].forEach(k => {
        const btn = document.getElementById(`sa-style-${k}`);
        if (btn) btn.classList.toggle("active-btn", k === currentStudioUiStyle);
      });
      ["auto", "dark", "light"].forEach(m => {
        const btn = document.getElementById(`sa-mode-${m}`);
        if (btn) btn.classList.toggle("active-btn", m === currentStudioThemeMode);
      });
      const picker = document.getElementById("sa-accent-picker");
      if (picker && /^#[0-9A-Fa-f]{6}$/.test(currentStudioUiAccent)) {
        picker.value = currentStudioUiAccent;
      }
    }

    function closeStudioAppearanceModal() {
      const modal = document.getElementById("studio-appearance-modal");
      if (modal) modal.style.display = "none";
    }

    function handleStudioSystemThemeChange(e) {
      if (currentStudioThemeMode === "auto") {
        applyStudioTheme(e.matches);
      }
    }
    if (studioSystemThemeMedia.addEventListener) {
      studioSystemThemeMedia.addEventListener("change", handleStudioSystemThemeChange);
    } else if (studioSystemThemeMedia.addListener) {
      studioSystemThemeMedia.addListener(handleStudioSystemThemeChange);
    }

    function setStudioTheme(mode) {
      currentStudioThemeMode = mode;
      try { localStorage.setItem("prk_studio_theme", mode); } catch (_) {}

      const btnAuto = document.getElementById("btn-studio-theme-auto");
      const btnDark = document.getElementById("btn-studio-theme-dark");
      const btnLight = document.getElementById("btn-studio-theme-light");
      if (btnAuto) btnAuto.classList.toggle("active", mode === "auto");
      if (btnDark) btnDark.classList.toggle("active", mode === "dark");
      if (btnLight) btnLight.classList.toggle("active", mode === "light");

      const isLight = (mode === "auto") ? studioSystemThemeMedia.matches : (mode === "light");
      applyStudioTheme(isLight);
    }

    function switchPreviewTheme(theme) {
      activePreviewTheme = theme;
      try { localStorage.setItem("pk_preview_theme", theme); } catch (_) {}
      const scrollArea = document.getElementById("preview-scroll-area");
      const mdBody = document.getElementById("readme-preview-content");
      const tabSync = document.getElementById("tab-preview-sync");
      const tabDark = document.getElementById("tab-dark");
      const tabLight = document.getElementById("tab-light");
      const liveBox = document.getElementById("live-svg-box");

      if (tabSync) tabSync.classList.toggle("active", theme === "sync");
      if (tabDark) tabDark.classList.toggle("active", theme === "dark");
      if (tabLight) tabLight.classList.toggle("active", theme === "light");

      let effectiveTheme = theme;
      if (theme === "sync") {
        const isStudioLight = (currentStudioThemeMode === "auto")
          ? studioSystemThemeMedia.matches
          : (currentStudioThemeMode === "light");
        effectiveTheme = isStudioLight ? "light" : "dark";
      }

      const readmeWrapper = document.querySelector(".gh-readme-wrapper");
      if (effectiveTheme === "light") {
        if (scrollArea) {
          scrollArea.classList.remove("dark-theme");
          scrollArea.classList.add("light-theme");
          scrollArea.setAttribute("data-color-mode", "light");
          scrollArea.setAttribute("data-theme", "light");
        }
        if (readmeWrapper) {
          readmeWrapper.classList.remove("dark-theme");
          readmeWrapper.classList.add("light-theme");
          readmeWrapper.setAttribute("data-color-mode", "light");
          readmeWrapper.setAttribute("data-theme", "light");
        }
        if (mdBody) {
          mdBody.setAttribute("data-color-mode", "light");
          mdBody.setAttribute("data-theme", "light");
        }
        if (liveBox) liveBox.classList.add("light-preview");
      } else {
        if (scrollArea) {
          scrollArea.classList.remove("light-theme");
          scrollArea.classList.add("dark-theme");
          scrollArea.setAttribute("data-color-mode", "dark");
          scrollArea.setAttribute("data-theme", "dark");
        }
        if (readmeWrapper) {
          readmeWrapper.classList.remove("light-theme");
          readmeWrapper.classList.add("dark-theme");
          readmeWrapper.setAttribute("data-color-mode", "dark");
          readmeWrapper.setAttribute("data-theme", "dark");
        }
        if (mdBody) {
          mdBody.setAttribute("data-color-mode", "dark");
          mdBody.setAttribute("data-theme", "dark");
        }
        if (liveBox) liveBox.classList.remove("light-preview");
      }
      const catSidebar = document.getElementById("catalog-sidebar");
      if (catSidebar) {
        catSidebar.classList.toggle("light-catalog", effectiveTheme === "light");
      }
      document.querySelectorAll(".catalog-card-preview").forEach(el => {
        el.classList.toggle("light-preview", effectiveTheme === "light");
      });
      loadCompiledPreview();
      renderCurrentBlock(false);
      updateCatalogPreviews(true);
    }

    // --- View Mode vs Edit Mode vs Text (Raw Markdown) Mode Logic ---
    let currentStudioMode = "edit";
    let cachedEditHtml = "";
    let cachedViewHtml = "";

    async function setStudioMode(mode) {
      const prevMode = currentStudioMode;
      if (prevMode === "text" && mode !== "text" && textEditorDirty) {
        await applyFullTextEditorChanges(false);
      }
      currentStudioMode = mode;
      try { localStorage.setItem("pk_studio_mode", mode); } catch (_) {}
      const editTab = document.getElementById("tab-mode-edit");
      const viewTab = document.getElementById("tab-mode-view");
      const textTab = document.getElementById("tab-mode-text");
      const previewArea = document.getElementById("readme-preview-content");
      const textWrap = document.getElementById("readme-text-editor-wrap");
      const textArea = document.getElementById("txt-full-template");

      if (editTab) editTab.classList.toggle("active", mode === "edit");
      if (viewTab) viewTab.classList.toggle("active", mode === "view");
      if (textTab) textTab.classList.toggle("active", mode === "text");

      if (mode === "text") {
        if (previewArea) previewArea.style.display = "none";
        if (textWrap) textWrap.style.display = "flex";
        if (textArea && !textEditorDirty) {
          textArea.value = currentTemplateRawContent || "";
        }
        const statusEl = document.getElementById("text-editor-status");
        if (statusEl) statusEl.innerText = textEditorDirty ? "UNSAVED EDITS" : "SYNCED";
      } else if (mode === "view") {
        if (textWrap) textWrap.style.display = "none";
        if (previewArea) {
          previewArea.style.display = "";
          previewArea.classList.add("view-mode");
          if (cachedViewHtml) {
            previewArea.innerHTML = cachedViewHtml;
          }
        }
      } else {
        if (textWrap) textWrap.style.display = "none";
        if (previewArea) {
          previewArea.style.display = "";
          previewArea.classList.remove("view-mode");
          if (cachedEditHtml) {
            previewArea.innerHTML = cachedEditHtml;
          }
          if (currentEditingBlockId !== null) {
            highlightBlockInPreview(currentEditingBlockId);
          }
        }
      }
    }

    function onFullTextEditorInput() {
      textEditorDirty = true;
      const statusEl = document.getElementById("text-editor-status");
      if (statusEl) statusEl.innerText = "MODIFIED (CTRL+S TO APPLY)";
    }

    async function applyFullTextEditorChanges(switchToPreview = false) {
      const textArea = document.getElementById("txt-full-template");
      if (!textArea) return;
      const updated = textArea.value;
      try {
        const resp = await window.studioFetch("/api/template/restore", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content: updated })
        });
        if (resp.ok) {
          currentTemplateRawContent = updated;
          textEditorDirty = false;
          const statusEl = document.getElementById("text-editor-status");
          if (statusEl) statusEl.innerText = "SYNCED";
          markDraftDirty();
          flashNotification("[OK] MARKDOWN UPDATED & RECOMPILED", "var(--studio-green)");
          await loadTemplateBlocks(currentEditingBlockId);
          await loadCompiledPreview();
          if (switchToPreview) {
            await setStudioMode("edit");
          }
        } else {
          alert("Failed to apply Markdown changes: " + await resp.text());
        }
      } catch (err) {
        alert("Error applying Markdown: " + err);
      }
    }

    function copyFullTemplateMarkdown() {
      const textArea = document.getElementById("txt-full-template");
      const content = textArea ? textArea.value : (currentTemplateRawContent || "");
      navigator.clipboard.writeText(content).then(() => {
        flashNotification("[OK] RAW MARKDOWN COPIED", "var(--studio-cyan)");
      });
    }

    function discardFullTextEditorChanges() {
      const textArea = document.getElementById("txt-full-template");
      if (textArea) textArea.value = currentTemplateRawContent || "";
      textEditorDirty = false;
      const statusEl = document.getElementById("text-editor-status");
      if (statusEl) statusEl.innerText = "SYNCED";
      flashNotification("[OK] TEXT EDITS DISCARDED", "var(--studio-amber)");
    }

    // --- 3-Tier Architecture: Style (3) -> Theme (5) -> Color Preset ---
    const STYLE_CANONICAL_THEMES_MAP = {
      pixel: ["cyberpunk", "tactical", "minimal"],
      modern: ["modern-clean"],
      sketch: ["rough-doodle"]
    };

    const THEME_PRESETS_MAP = {
      "cyberpunk": ["cyberpunk", "neon-matrix", "matrix", "synthwave", "amber"],
      "tactical": ["tactical", "amber"],
      "minimal": ["minimal", "tokyo", "clean-mono"],
      "modern-clean": ["slate-dark", "nordic-frost", "linear-violet", "emerald-clean", "modern-slate", "clean-mono"],
      "rough-doodle": ["excali-dark", "whiteboard", "notebook-graph", "blueprint-sketch"]
    };

    // Backward-compatible alias for existing extensions
    const STYLE_THEMES_MAP = {
      pixel: ["cyberpunk", "tactical", "minimal", "amber", "tokyo", "matrix"],
      modern: ["modern-clean", "slate-dark", "nordic-frost", "linear-violet", "emerald-clean"],
      sketch: ["rough-doodle", "excali-dark", "whiteboard", "notebook-graph", "blueprint-sketch"]
    };

    window.STYLE_CANONICAL_THEMES_MAP = STYLE_CANONICAL_THEMES_MAP;
    window.THEME_PRESETS_MAP = THEME_PRESETS_MAP;
    window.STYLE_THEMES_MAP = STYLE_THEMES_MAP;

    function getStyleAndThemeForPreset(preset) {
      if (!preset) return { style: "pixel", theme: "cyberpunk" };
      for (const [theme, pList] of Object.entries(THEME_PRESETS_MAP)) {
        if (pList.includes(preset) || theme === preset) {
          for (const [st, thList] of Object.entries(STYLE_CANONICAL_THEMES_MAP)) {
            if (thList.includes(theme)) {
              return { style: st, theme: theme };
            }
          }
        }
      }
      return { style: "pixel", theme: "cyberpunk" };
    }

    function getStyleForPreset(preset) {
      return getStyleAndThemeForPreset(preset).style;
    }

    function updateThemeOptions(selectEl, style, selectedTheme = null) {
      if (!selectEl) return;
      const themes = STYLE_CANONICAL_THEMES_MAP[style] || STYLE_CANONICAL_THEMES_MAP.pixel;
      selectEl.innerHTML = "";
      themes.forEach(t => {
        const opt = document.createElement("option");
        opt.value = t;
        opt.textContent = t.replace(/-/g, " ").toUpperCase();
        selectEl.appendChild(opt);
      });
      if (selectedTheme && themes.includes(selectedTheme)) {
        selectEl.value = selectedTheme;
      } else {
        selectEl.value = themes[0];
      }
    }

    function updatePresetOptions(selectEl, theme, includeCustom = false, selectedPreset = null) {
      if (!selectEl) return;
      const presets = THEME_PRESETS_MAP[theme] || (THEME_PRESETS_MAP["cyberpunk"]);
      selectEl.innerHTML = "";
      presets.forEach(p => {
        const opt = document.createElement("option");
        opt.value = p;
        opt.textContent = p.replace(/-/g, " ").toUpperCase();
        selectEl.appendChild(opt);
      });
      if (includeCustom) {
        const customOpt = document.createElement("option");
        customOpt.value = "custom";
        customOpt.textContent = "CUSTOM (HEX PICKERS)";
        selectEl.appendChild(customOpt);
      }
      if (selectedPreset && (presets.includes(selectedPreset) || (includeCustom && selectedPreset === "custom"))) {
        selectEl.value = selectedPreset;
      } else {
        selectEl.value = presets[0];
      }
    }

    // 3-Tier Controls in Top Navbar
    function selectTopNavStyle(style) {
      // 1. Update Top Nav segmented buttons
      ["pixel", "modern", "sketch"].forEach(s => {
        const btn = document.getElementById(`btn-top-style-${s}`);
        if (btn) {
          if (s === style) btn.classList.add("active");
          else btn.classList.remove("active");
        }
      });

      // 2. Sync Inspector Global Style selector
      const selGlobalStyle = document.getElementById("sel-global-style");
      if (selGlobalStyle && selGlobalStyle.value !== style) {
        selGlobalStyle.value = style;
      }

      // 3. Update Theme options for Top Nav and Inspector
      const topNavThemeSelect = document.getElementById("top-nav-theme-select");
      const selGlobalTheme = document.getElementById("sel-global-theme");
      const currTheme = selGlobalTheme ? selGlobalTheme.value : null;

      updateThemeOptions(topNavThemeSelect, style, currTheme);
      updateThemeOptions(selGlobalTheme, style, currTheme);

      const activeTheme = selGlobalTheme ? selGlobalTheme.value : STYLE_CANONICAL_THEMES_MAP[style][0];

      // 4. Update Preset options for Top Nav and Inspector
      const topNavPresetSelect = document.getElementById("top-nav-preset-select");
      const selGlobalPreset = document.getElementById("sel-global-preset");
      const currPreset = (selGlobalPreset && selGlobalPreset.value !== "custom") ? selGlobalPreset.value : null;

      updatePresetOptions(topNavPresetSelect, activeTheme, false, currPreset);
      updatePresetOptions(selGlobalPreset, activeTheme, true, currPreset);

      onGlobalPresetChange();
    }

    function onTopNavThemeChange() {
      const topNavThemeSelect = document.getElementById("top-nav-theme-select");
      const selGlobalTheme = document.getElementById("sel-global-theme");
      if (topNavThemeSelect && selGlobalTheme) {
        selGlobalTheme.value = topNavThemeSelect.value;
      }
      const activeTheme = topNavThemeSelect ? topNavThemeSelect.value : "cyberpunk";

      const topNavPresetSelect = document.getElementById("top-nav-preset-select");
      const selGlobalPreset = document.getElementById("sel-global-preset");
      updatePresetOptions(topNavPresetSelect, activeTheme, false);
      updatePresetOptions(selGlobalPreset, activeTheme, true);

      onGlobalPresetChange();
    }

    function onTopNavPresetChange() {
      const topNavPresetSelect = document.getElementById("top-nav-preset-select");
      const selGlobalPreset = document.getElementById("sel-global-preset");
      if (topNavPresetSelect && selGlobalPreset) {
        selGlobalPreset.value = topNavPresetSelect.value;
        onGlobalPresetChange();
      }
    }

    function onGlobalStyleChange() {
      const selGlobalStyle = document.getElementById("sel-global-style");
      if (selGlobalStyle) {
        selectTopNavStyle(selGlobalStyle.value);
      }
    }

    function onGlobalThemeChange() {
      const selGlobalTheme = document.getElementById("sel-global-theme");
      const topNavThemeSelect = document.getElementById("top-nav-theme-select");
      if (selGlobalTheme && topNavThemeSelect) {
        topNavThemeSelect.value = selGlobalTheme.value;
      }
      const activeTheme = selGlobalTheme ? selGlobalTheme.value : "cyberpunk";

      const topNavPresetSelect = document.getElementById("top-nav-preset-select");
      const selGlobalPreset = document.getElementById("sel-global-preset");
      updatePresetOptions(topNavPresetSelect, activeTheme, false);
      updatePresetOptions(selGlobalPreset, activeTheme, true);

      onGlobalPresetChange();
    }

    function onBlockStyleChange() {
      const selStyle = document.getElementById("sel-style");
      const selTheme = document.getElementById("sel-theme");
      const selPreset = document.getElementById("sel-preset");
      if (selStyle && selTheme) {
        updateThemeOptions(selTheme, selStyle.value);
        const activeTheme = selTheme.value;
        if (selPreset) {
          updatePresetOptions(selPreset, activeTheme, false);
        }
        onBlockPresetChange();
      }
    }

    function onBlockThemeChange() {
      const selTheme = document.getElementById("sel-theme");
      const selPreset = document.getElementById("sel-preset");
      if (selTheme && selPreset) {
        updatePresetOptions(selPreset, selTheme.value, false);
        onBlockPresetChange();
      }
    }

    function onBlockPresetChange() {
      const selPreset = document.getElementById("sel-preset");
      const preset = selPreset ? selPreset.value : "cyberpunk";
      if (PRESET_COLORS[preset]) {
        document.getElementById("inp-primary").value = PRESET_COLORS[preset].primary;
        document.getElementById("picker-primary").value = PRESET_COLORS[preset].primary;
        document.getElementById("inp-accent").value = PRESET_COLORS[preset].accent;
        document.getElementById("picker-accent").value = PRESET_COLORS[preset].accent;
        if (document.getElementById("inp-tertiary")) {
          document.getElementById("inp-tertiary").value = PRESET_COLORS[preset].tertiary || "#ff0055";
          document.getElementById("picker-tertiary").value = PRESET_COLORS[preset].tertiary || "#ff0055";
        }
      }
      debounceRender();
    }

    // --- Global Theme Logic ---
    function onGlobalPresetChange() {
      const selGlobalPreset = document.getElementById("sel-global-preset");
      const preset = selGlobalPreset ? selGlobalPreset.value : "cyberpunk";
      const primPicker = document.getElementById("picker-global-primary");
      const primText = document.getElementById("inp-global-primary");
      const accPicker = document.getElementById("picker-global-accent");
      const accText = document.getElementById("inp-global-accent");
      const tertPicker = document.getElementById("picker-global-tertiary");
      const tertText = document.getElementById("inp-global-tertiary");

      // Keep top nav preset select in sync if not custom
      const topNavPresetSelect = document.getElementById("top-nav-preset-select");
      if (topNavPresetSelect && preset !== "custom") {
        topNavPresetSelect.value = preset;
      }

      if (preset === "custom") {
        primPicker.style.boxShadow = "0 0 6px var(--studio-teal)";
        accPicker.style.boxShadow = "0 0 6px var(--studio-purple)";
        if (tertPicker) tertPicker.style.boxShadow = "0 0 6px #ff0055";
        return;
      }
      primPicker.style.boxShadow = "none";
      accPicker.style.boxShadow = "none";
      if (tertPicker) tertPicker.style.boxShadow = "none";

      if (PRESET_COLORS[preset]) {
        primPicker.value = PRESET_COLORS[preset].primary;
        primText.value = PRESET_COLORS[preset].primary;
        accPicker.value = PRESET_COLORS[preset].accent;
        accText.value = PRESET_COLORS[preset].accent;
        if (tertPicker && tertText) {
          tertPicker.value = PRESET_COLORS[preset].tertiary || "#ff0055";
          tertText.value = PRESET_COLORS[preset].tertiary || "#ff0055";
        }
      }
      if (typeof updateCatalogPreviews === "function") {
        updateCatalogPreviews();
      }
    }

    function onGlobalModeChange() {
      if (typeof updateCatalogPreviews === "function") {
        updateCatalogPreviews();
      }
    }

    function syncGlobalColor(type, from) {
      const picker = document.getElementById(`picker-global-${type}`);
      const text = document.getElementById(`inp-global-${type}`);
      if (from === "picker") {
        text.value = picker.value;
      } else {
        if (/^#[0-9A-Fa-f]{6}$/.test(text.value)) {
          picker.value = text.value;
        }
      }
      const selPreset = document.getElementById("sel-global-preset");
      if (selPreset && selPreset.value !== "custom") {
        selPreset.value = "custom";
        onGlobalPresetChange();
      } else if (typeof updateCatalogPreviews === "function") {
        updateCatalogPreviews();
      }
    }

    async function applyGlobalThemeToAllBlocks(force = false) {
      const activeStyleBtn = document.querySelector(".style-switch-group .seg-btn.active");
      const gStyle = activeStyleBtn ? (activeStyleBtn.id.replace("btn-top-style-", "") || "pixel") : (document.getElementById("sel-global-style") ? document.getElementById("sel-global-style").value : "pixel");
      const gTheme = document.getElementById("top-nav-theme-select") ? document.getElementById("top-nav-theme-select").value : (document.getElementById("sel-global-theme") ? document.getElementById("sel-global-theme").value : "cyberpunk");
      const selGlobalPreset = document.getElementById("sel-global-preset");
      const topNavPreset = document.getElementById("top-nav-preset-select");
      const gPreset = (selGlobalPreset && selGlobalPreset.value === "custom")
        ? "custom"
        : (topNavPreset ? topNavPreset.value : (selGlobalPreset ? selGlobalPreset.value : "cyberpunk"));
      const gMode = document.getElementById("sel-global-mode") ? document.getElementById("sel-global-mode").value : "auto";
      const gPrim = document.getElementById("inp-global-primary").value.trim();
      const gAcc = document.getElementById("inp-global-accent").value.trim();
      const gTert = document.getElementById("inp-global-tertiary") ? document.getElementById("inp-global-tertiary").value.trim() : "";

      try {
        const resp = await window.studioFetch("/api/template/apply_global_theme", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            style: gStyle,
            theme: gTheme,
            preset: gPreset,
            mode: gMode,
            primary: gPrim,
            accent: gAcc,
            tertiary: gTert,
            force: !!force
          })
        });
        if (resp.ok) {
          const msg = force ? "[OK] FORCE OVERRIDE APPLIED TO ALL BLOCKS" : "[OK] SOFT APPLY COMPLETED (ACCENTS PRESERVED)";
          flashNotification(msg, "var(--studio-green)");
          markDraftDirty();
          await loadTemplateBlocks(currentEditingBlockId);
          await loadCompiledPreview();
        } else {
          const err = await resp.text();
          alert("Failed to apply global theme: " + err);
        }
      } catch (err) {
        console.error("Error applying global theme:", err);
        alert("Error applying global theme: " + err);
      }
    }

    // --- Block Level Theme & Preset / Custom Hex Interaction ---
    function onInheritThemeToggle() {
      const inherit = document.getElementById("chk-inherit-theme").checked;
      const overrideBox = document.getElementById("block-theme-override-controls");
      if (inherit) {
        overrideBox.style.display = "none";
      } else {
        overrideBox.style.display = "block";
      }
      debounceRender();
    }

    function onBlockColorModeToggle() {
      const isCustom = document.getElementById("rad-custom").checked;
      const row = document.getElementById("row-custom-colors");
      if (isCustom) {
        row.style.opacity = "1";
        row.style.pointerEvents = "auto";
      } else {
        row.style.opacity = "0.4";
        row.style.pointerEvents = "none";
        onBlockPresetChange();
      }
      debounceRender();
    }

    function syncBlockColor(type, from) {
      document.getElementById("rad-custom").checked = true;
      document.getElementById("row-custom-colors").style.opacity = "1";
      document.getElementById("row-custom-colors").style.pointerEvents = "auto";

      const picker = document.getElementById(`picker-${type}`);
      const text = document.getElementById(`inp-${type}`);
      if (from === "picker") {
        text.value = picker.value;
      } else {
        if (/^#[0-9A-Fa-f]{6}$/.test(text.value)) {
          picker.value = text.value;
        }
      }
      debounceRender();
    }

    const GITHUB_ALERT_COLORS = {
      NOTE: "#2f81f7",
      TIP: "#238636",
      IMPORTANT: "#8957e5",
      WARNING: "#d29922",
      CAUTION: "#f85149",
      CRITICAL: "#f85149",
      SUCCESS: "#238636",
      INFO: "#8957e5"
    };

    function onQuoteBadgeChange() {
      const badge = document.getElementById("sel-quote-badge").value.toUpperCase();
      const isCustom = document.getElementById("chk-quote-custom-badge").checked;
      if (!isCustom && GITHUB_ALERT_COLORS[badge]) {
        document.getElementById("picker-quote-badge-color").value = GITHUB_ALERT_COLORS[badge];
        document.getElementById("inp-quote-badge-color").value = GITHUB_ALERT_COLORS[badge];
      }
      debounceRender();
    }

    function onQuoteCustomBadgeToggle() {
      const isCustom = document.getElementById("chk-quote-custom-badge").checked;
      document.getElementById("quote-badge-color-group").style.display = isCustom ? "block" : "none";
      if (!isCustom) {
        const badge = document.getElementById("sel-quote-badge").value.toUpperCase();
        if (GITHUB_ALERT_COLORS[badge]) {
          document.getElementById("picker-quote-badge-color").value = GITHUB_ALERT_COLORS[badge];
          document.getElementById("inp-quote-badge-color").value = GITHUB_ALERT_COLORS[badge];
        }
      }
      updateContextualVisibility();
      debounceRender();
    }

    function syncQuoteBadgeColor(from) {
      const picker = document.getElementById("picker-quote-badge-color");
      const text = document.getElementById("inp-quote-badge-color");
      if (from === "picker") {
        text.value = picker.value;
      } else {
        if (/^#[0-9A-Fa-f]{6}$/.test(text.value)) picker.value = text.value;
      }
      debounceRender();
    }

    function onCalloutTypeChange() {
      const ctype = document.getElementById("sel-callout-type").value.toUpperCase();
      const isCustom = document.getElementById("chk-callout-custom-badge").checked;
      if (!isCustom && GITHUB_ALERT_COLORS[ctype]) {
        document.getElementById("picker-callout-badge-color").value = GITHUB_ALERT_COLORS[ctype];
        document.getElementById("inp-callout-badge-color").value = GITHUB_ALERT_COLORS[ctype];
      }
      debounceRender();
    }

    function onCalloutCustomBadgeToggle() {
      const isCustom = document.getElementById("chk-callout-custom-badge").checked;
      document.getElementById("callout-badge-color-group").style.display = isCustom ? "block" : "none";
      if (!isCustom) {
        const ctype = document.getElementById("sel-callout-type").value.toUpperCase();
        if (GITHUB_ALERT_COLORS[ctype]) {
          document.getElementById("picker-callout-badge-color").value = GITHUB_ALERT_COLORS[ctype];
          document.getElementById("inp-callout-badge-color").value = GITHUB_ALERT_COLORS[ctype];
        }
      }
      updateContextualVisibility();
      debounceRender();
    }

    function syncCalloutBadgeColor(from) {
      const picker = document.getElementById("picker-callout-badge-color");
      const text = document.getElementById("inp-callout-badge-color");
      if (from === "picker") {
        text.value = picker.value;
      } else {
        if (/^#[0-9A-Fa-f]{6}$/.test(text.value)) picker.value = text.value;
      }
      debounceRender();
    }

    function syncProgressInput(from) {
      const rng = document.getElementById("rng-progress-val");
      const num = document.getElementById("inp-progress-val");
      const lbl = document.getElementById("lbl-progress-num");
      if (from === "range") {
        num.value = rng.value;
      } else {
        rng.value = num.value;
      }
      lbl.innerText = `${rng.value}%`;
      debounceRender();
    }

    function addSampleMilestone() {
      const area = document.getElementById("inp-timeline-milestones");
      const count = area.value.split("\n").filter(l => l.trim()).length + 1;
      const sample = `milestone title="PHASE ${count}: MILESTONE" date="2026-Q${count % 4 + 1}" status="PLANNED" desc="Milestone deliverables and specification"`;
      if (area.value.trim()) {
        area.value = area.value.trim() + "\n" + sample;
      } else {
        area.value = sample;
      }
      debounceRender();
    }

    function updateContextualVisibility() {
      const btype = document.getElementById("sel-type").value;
      if (btype === "chip") {
        const ct = document.getElementById("sel-chip-type").value;
        const gh = document.getElementById("sel-chip-gh").value;
        const gDecay = document.getElementById("group-decay-dir");
        const rChipForm = document.getElementById("row-chip-form");
        if (gDecay) {
          const isDecay = (ct === "decay");
          gDecay.style.display = isDecay ? "flex" : "none";
          if (rChipForm) rChipForm.style.gridTemplateColumns = isDecay ? "1fr 1fr" : "1fr";
        }
        const gRepo = document.getElementById("group-chip-repo");
        const rChipGh = document.getElementById("row-chip-gh");
        if (gRepo) {
          const hasGh = (gh !== "");
          gRepo.style.display = hasGh ? "flex" : "none";
          if (rChipGh) rChipGh.style.gridTemplateColumns = hasGh ? "1fr 1fr" : "1fr";
        }
      } else if (btype === "header") {
        const isCompact = document.getElementById("chk-compact").checked;
        const gSpecs = document.getElementById("group-header-specs");
        if (gSpecs) {
          gSpecs.style.display = isCompact ? "none" : "flex";
        }
      } else if (btype === "frame") {
        const fType = document.getElementById("sel-frame-type").value;
        const isBottom = (fType === "bottom");
        const gTag = document.getElementById("group-frame-tag");
        const rCap = document.getElementById("row-frame-cap");
        const gTitle = document.getElementById("group-frame-title");
        const gTagUrl = document.getElementById("group-frame-tag-url");
        const rLinks = document.getElementById("row-frame-links");

        if (gTag) gTag.style.display = isBottom ? "none" : "flex";
        if (rCap) rCap.style.gridTemplateColumns = isBottom ? "1fr" : "1fr 1fr";
        if (gTitle) gTitle.style.display = isBottom ? "none" : "flex";
        if (gTagUrl) gTagUrl.style.display = isBottom ? "none" : "flex";
        if (rLinks) rLinks.style.gridTemplateColumns = isBottom ? "1fr" : "1fr 1fr";
      } else if (btype === "quote") {
        const isCustom = document.getElementById("chk-quote-custom-badge").checked;
        const rBadge = document.getElementById("row-quote-badge");
        if (rBadge) rBadge.style.gridTemplateColumns = isCustom ? "1fr 1fr" : "1fr";
      } else if (btype === "callout") {
        const isCustom = document.getElementById("chk-callout-custom-badge").checked;
        const rBadge = document.getElementById("row-callout-badge");
        if (rBadge) rBadge.style.gridTemplateColumns = isCustom ? "1fr 1fr" : "1fr";
      }
    }

    function selectBlockFromPreview(blockId, event) {
      if (event) event.stopPropagation();
      openInspector();
      switchEditorMode('edit');

      const foundIdx = templateBlocks.findIndex(b => b.id === blockId);
      if (foundIdx !== -1) {
        document.getElementById("sel-existing-block").value = foundIdx;
        onSelectExistingBlock();
      }
      highlightBlockInPreview(blockId);
    }

    function highlightBlockInPreview(blockId) {
      document.querySelectorAll(".pk-block-wrapper").forEach(el => {
        el.classList.remove("selected-block");
      });
      const el = document.getElementById(`pk-block-${blockId}`);
      if (el) {
        el.classList.add("selected-block");
      }
    }

    function openInsertAt(afterId, event) {
      if (event) event.stopPropagation();
      targetInsertAfterId = afterId;
      openInspector();
      switchEditorMode('insert');

      const heading = document.getElementById("lbl-inspector-heading");
      heading.innerText = (afterId === -1) ? "Insert Block at Top" : `Insert Block after #${afterId}`;

      document.getElementById("sel-type").value = "header";
      onTypeChange(true);
      document.getElementById("inp-title").value = "NEW PIXEL SECTION";
      document.getElementById("inp-subtitle").value = "SECTION DESCRIPTION // SUBTITLE";
      document.getElementById("inp-tag").value = "STATUS_OK";
      renderCurrentBlock();
    }

    function cancelInsertMode() {
      switchEditorMode('edit');
      if (templateBlocks.length > 0) {
        onSelectExistingBlock();
      } else {
        const emptyState = document.getElementById("inspector-empty-state");
        const editorContainer = document.getElementById("block-editor-container");
        if (emptyState) emptyState.style.display = "flex";
        if (editorContainer) editorContainer.style.display = "none";
      }
    }

    function switchEditorMode(mode) {
      editorMode = mode;
      const grpExisting = document.getElementById("group-existing-blocks");
      const editActions = document.getElementById("edit-mode-actions");
      const insertActions = document.getElementById("insert-mode-actions");
      const heading = document.getElementById("lbl-inspector-heading");
      const selType = document.getElementById("sel-type");
      const badgeLock = document.getElementById("badge-lock-type");
      const emptyState = document.getElementById("inspector-empty-state");
      const editorContainer = document.getElementById("block-editor-container");

      if (mode === "edit") {
        grpExisting.style.display = "flex";
        editActions.style.display = "grid";
        insertActions.style.display = "none";
        heading.innerText = "Block Parameters";
        selType.disabled = true;
        selType.title = "Block type cannot be changed after creation. To use another type, insert a new block.";
        if (badgeLock) badgeLock.style.display = "inline-block";
        if (templateBlocks.length === 0 || currentEditingBlockId === null) {
          if (emptyState) emptyState.style.display = "flex";
          if (editorContainer) editorContainer.style.display = "none";
        } else {
          if (emptyState) emptyState.style.display = "none";
          if (editorContainer) {
            editorContainer.style.display = "flex";
            editorContainer.style.flexDirection = "column";
          }
        }
      } else {
        grpExisting.style.display = "none";
        editActions.style.display = "none";
        insertActions.style.display = "grid";
        selType.disabled = false;
        selType.title = "";
        if (badgeLock) badgeLock.style.display = "none";
        if (emptyState) emptyState.style.display = "none";
        if (editorContainer) {
          editorContainer.style.display = "flex";
          editorContainer.style.flexDirection = "column";
        }
      }
    }

    async function loadTemplateBlocks(preferredId = null, resetSnapshot = false) {
      try {
        const resp = await window.studioFetch("/api/template/blocks");
        if (resp.ok) {
          const data = await resp.json();
          templateBlocks = data.blocks || [];
          if (typeof data.raw_content === "string") {
            currentTemplateRawContent = data.raw_content;
            if (initialTemplateSnapshot === null || resetSnapshot) {
              initialTemplateSnapshot = data.raw_content;
            }
            const textArea = document.getElementById("txt-full-template");
            if (textArea && !textEditorDirty) {
              textArea.value = data.raw_content;
            }
          }
          if (typeof data.is_starter === "boolean") {
            updateStarterBanner(data.is_starter);
          }
          const sel = document.getElementById("sel-existing-block");
          sel.innerHTML = "";

          const badge = document.getElementById("block-counter-badge");
          if (badge) badge.innerText = `${templateBlocks.length} blocks`;

          const emptyState = document.getElementById("inspector-empty-state");
          const editorContainer = document.getElementById("block-editor-container");

          if (templateBlocks.length === 0) {
            sel.innerHTML = "<option value=''>No blocks found</option>";
            currentEditingBlockId = null;
            if (emptyState) emptyState.style.display = "flex";
            if (editorContainer) editorContainer.style.display = "none";
            return;
          }

          templateBlocks.forEach((blk, idx) => {
            const opt = document.createElement("option");
            opt.value = idx;
            const btype = blk.type.toUpperCase();
            const title = blk.attrs.title || blk.attrs.text || blk.attrs.label || blk.attrs.status || (blk.type === "divider" ? "DIVIDER" : "");
            const displayTitle = title ? ` // ${title.slice(0, 30)}` : "";
            opt.innerText = `#${blk.id} ${btype}${displayTitle}`;
            sel.appendChild(opt);
          });

          let targetIndex = 0;
          if (preferredId !== null) {
            const foundIdx = templateBlocks.findIndex(b => b.id === preferredId);
            if (foundIdx !== -1) targetIndex = foundIdx;
          }
          sel.value = targetIndex;
          if (editorMode === "edit" && templateBlocks[targetIndex]) {
            onSelectExistingBlock();
          }
        }
      } catch (e) {
        console.error("Failed to load template blocks:", e);
      }
    }

    function onSelectExistingBlock() {
      const sel = document.getElementById("sel-existing-block");
      const idx = parseInt(sel.value, 10);
      const emptyState = document.getElementById("inspector-empty-state");
      const editorContainer = document.getElementById("block-editor-container");

      if (isNaN(idx) || !templateBlocks[idx]) {
        currentEditingBlockId = null;
        if (emptyState) emptyState.style.display = "flex";
        if (editorContainer) editorContainer.style.display = "none";
        return;
      }

      if (emptyState) emptyState.style.display = "none";
      if (editorContainer) {
        editorContainer.style.display = "flex";
        editorContainer.style.flexDirection = "column";
      }

      const blk = templateBlocks[idx];
      currentEditingBlockId = blk.id;
      currentEditingBlockOriginal = blk;

      const heading = document.getElementById("lbl-inspector-heading");
      heading.innerText = `#${blk.id} ${blk.type.toUpperCase()}`;

      const selType = document.getElementById("sel-type");
      selType.value = blk.type;
      onTypeChange(false);

      const attrs = blk.attrs || {};

      // Check whether this block uses custom theme overrides or inherits
      const hasCustomStyle = !!attrs.style;
      const hasCustomTheme = !!attrs.theme;
      const hasCustomPreset = !!attrs.preset;
      const hasCustomColors = !!(attrs.primary || attrs.accent || attrs.tertiary);
      const isCustomOverride = hasCustomStyle || hasCustomTheme || hasCustomPreset || hasCustomColors;

      const chkInherit = document.getElementById("chk-inherit-theme");
      chkInherit.checked = !isCustomOverride;
      onInheritThemeToggle();

      const resolved = getStyleAndThemeForPreset(attrs.preset);
      const blockStyle = attrs.style || resolved.style || "pixel";
      const blockTheme = attrs.theme || resolved.theme || "cyberpunk";

      const selStyle = document.getElementById("sel-style");
      if (selStyle) selStyle.value = blockStyle;
      const selTheme = document.getElementById("sel-theme");
      if (selTheme) updateThemeOptions(selTheme, blockStyle, blockTheme);
      const selPreset = document.getElementById("sel-preset");
      if (selPreset) {
        updatePresetOptions(selPreset, blockTheme, false, attrs.preset);
      }
      if (attrs.mode) document.getElementById("sel-mode").value = attrs.mode;

      if (hasCustomColors) {
        document.getElementById("rad-custom").checked = true;
        document.getElementById("row-custom-colors").style.opacity = "1";
        document.getElementById("row-custom-colors").style.pointerEvents = "auto";
        if (attrs.primary) {
          document.getElementById("inp-primary").value = attrs.primary;
          if (/^#[0-9A-Fa-f]{6}$/.test(attrs.primary)) document.getElementById("picker-primary").value = attrs.primary;
        }
        if (attrs.accent) {
          document.getElementById("inp-accent").value = attrs.accent;
          if (/^#[0-9A-Fa-f]{6}$/.test(attrs.accent)) document.getElementById("picker-accent").value = attrs.accent;
        }
        if (attrs.tertiary) {
          document.getElementById("inp-tertiary").value = attrs.tertiary;
          if (/^#[0-9A-Fa-f]{6}$/.test(attrs.tertiary)) document.getElementById("picker-tertiary").value = attrs.tertiary;
        }
      } else {
        document.getElementById("rad-preset").checked = true;
        document.getElementById("row-custom-colors").style.opacity = "0.4";
        document.getElementById("row-custom-colors").style.pointerEvents = "none";
        onBlockPresetChange();
      }

      // 1. Header
      document.getElementById("inp-title").value = attrs.title || attrs.text || attrs.label || attrs.status || "";
      document.getElementById("inp-subtitle").value = attrs.subtitle || attrs.sub || "";
      document.getElementById("inp-tag").value = attrs.tag || "";
      document.getElementById("inp-spec1").value = attrs.spec1 || "";
      document.getElementById("inp-spec2").value = attrs.spec2 || "";
      document.getElementById("inp-spec3").value = attrs.spec3 || "";
      document.getElementById("inp-tag-url").value = attrs.tag_url || attrs.tag_href || "";
      document.getElementById("inp-close-url").value = attrs.close_url || attrs.close_href || "";
      document.getElementById("chk-compact").checked = (attrs.compact === "true" || attrs.compact === "1");

      // 2. Timeline
      document.getElementById("inp-timeline-milestones").value = blk.body || "";

      // 3. Window
      document.getElementById("inp-window-title").value = attrs.title || "SYSTEM.WINDOW";
      document.getElementById("inp-window-tag").value = attrs.tag || "[SYS_LOG]";
      document.getElementById("inp-window-tag-url").value = attrs.tag_url || "";
      document.getElementById("inp-window-close-url").value = attrs.close_url || "";

      // 4. Terminal
      document.getElementById("inp-terminal-title").value = attrs.title || "HUD.TERMINAL";
      document.getElementById("sel-terminal-state").value = (attrs.state && attrs.state.toLowerCase() === "closed") ? "closed" : "open";

      // 5. Quote
      document.getElementById("inp-quote-title").value = attrs.title || "SPECIFICATION NOTICE";
      document.getElementById("inp-quote-sub").value = attrs.subtitle || "";
      const qBadgeVal = (attrs.badge || "NOTE").toUpperCase();
      document.getElementById("sel-quote-badge").value = qBadgeVal;
      if (attrs.badge_color) {
        document.getElementById("chk-quote-custom-badge").checked = true;
        document.getElementById("quote-badge-color-group").style.display = "block";
        document.getElementById("picker-quote-badge-color").value = attrs.badge_color;
        document.getElementById("inp-quote-badge-color").value = attrs.badge_color;
      } else {
        document.getElementById("chk-quote-custom-badge").checked = false;
        document.getElementById("quote-badge-color-group").style.display = "none";
        const defCol = GITHUB_ALERT_COLORS[qBadgeVal] || "#2f81f7";
        document.getElementById("picker-quote-badge-color").value = defCol;
        document.getElementById("inp-quote-badge-color").value = defCol;
      }

      // 6. Chip
      document.getElementById("inp-chip-text").value = attrs.text || attrs.title || "CHIP";
      if (attrs.type) document.getElementById("sel-chip-type").value = attrs.type;
      if (attrs.decay_dir) document.getElementById("sel-decay-dir").value = attrs.decay_dir;
      if (attrs.github) document.getElementById("sel-chip-gh").value = attrs.github;
      if (attrs.repo) document.getElementById("inp-chip-repo").value = attrs.repo;
      document.getElementById("inp-chip-width").value = attrs.width || "";
      document.getElementById("inp-chip-url").value = attrs.url || attrs.href || "";

      // 7. Metrics
      document.getElementById("inp-metrics-items").value = attrs.items || blk.body || "";
      document.getElementById("inp-metrics-label").value = attrs.label || attrs.title || "";
      document.getElementById("inp-metrics-val").value = attrs.value || attrs.subtitle || "";
      document.getElementById("inp-metrics-delta").value = attrs.delta || attrs.tag || "";
      document.getElementById("inp-metrics-status").value = attrs.status || "";

      // 8. Progress
      const pVal = parseInt(attrs.value || attrs.tag || "75", 10) || 75;
      document.getElementById("rng-progress-val").value = pVal;
      document.getElementById("inp-progress-val").value = pVal;
      document.getElementById("lbl-progress-num").innerText = `${pVal}%`;
      document.getElementById("inp-progress-label").value = attrs.label || attrs.title || "PROGRESS";
      document.getElementById("inp-progress-sub").value = attrs.sub || attrs.subtitle || "";

      // 9. Techstack
      document.getElementById("inp-techstack-items").value = attrs.items || attrs.subtitle || "python,cpp,docker,git";
      document.getElementById("inp-techstack-cols").value = attrs.columns || attrs.tag || "5";

      // 10. Callout
      const cTypeVal = (attrs.type || "note").toLowerCase();
      document.getElementById("sel-callout-type").value = cTypeVal;
      document.getElementById("inp-callout-title").value = attrs.title || "SYSTEM SPECIFICATION";
      document.getElementById("inp-callout-sub").value = attrs.subtitle || "";
      document.getElementById("chk-callout-quote").checked = (attrs.quote === "true" || attrs.quote === "1");
      if (attrs.badge_color) {
        document.getElementById("chk-callout-custom-badge").checked = true;
        document.getElementById("callout-badge-color-group").style.display = "block";
        document.getElementById("picker-callout-badge-color").value = attrs.badge_color;
        document.getElementById("inp-callout-badge-color").value = attrs.badge_color;
      } else {
        document.getElementById("chk-callout-custom-badge").checked = false;
        document.getElementById("callout-badge-color-group").style.display = "none";
        const defCol = GITHUB_ALERT_COLORS[cTypeVal.toUpperCase()] || "#2f81f7";
        document.getElementById("picker-callout-badge-color").value = defCol;
        document.getElementById("inp-callout-badge-color").value = defCol;
      }

      // 11. Frame
      if (attrs.type) document.getElementById("sel-frame-type").value = attrs.type;
      document.getElementById("inp-frame-title").value = attrs.title || "SYSTEM.CORE";
      document.getElementById("inp-frame-tag").value = attrs.tag || "[OPEN_HUD]";
      document.getElementById("inp-frame-tag-url").value = attrs.tag_url || "";
      document.getElementById("inp-frame-close-url").value = attrs.close_url || "";

      // 13. Splitter
      document.getElementById("inp-splitter-label").value = attrs.label || attrs.title || "[SUB_MODULE]";

      // 14. Footer
      document.getElementById("inp-footer-status").value = attrs.status || attrs.title || "SESSION_ACTIVE // STANDBY";
      document.getElementById("inp-footer-nav").value = attrs.nav || attrs.tag || "^ RETURN TO TOP";
      document.getElementById("inp-footer-sub").value = attrs.sub || attrs.subtitle || "";

      // 15. Social
      document.getElementById("inp-social-title").value = attrs.title || "READMEKIT";
      document.getElementById("inp-social-sub").value = attrs.subtitle || "";
      document.getElementById("inp-social-repo").value = attrs.repo || "Kazinagg/readme-kit";
      document.getElementById("inp-social-tags").value = attrs.tags || attrs.tag || "PYTHON,SVG";

      // 16. Starchart
      document.getElementById("inp-starchart-repo").value = attrs.repo || "Kazinagg/readme-kit";
      document.getElementById("inp-starchart-title").value = attrs.title || "STAR GROWTH TRAJECTORY";
      document.getElementById("inp-starchart-points").value = attrs.points || "15,65,190,480,950,1650";
      document.getElementById("inp-starchart-current").value = attrs.current || "1,650";
      document.getElementById("inp-starchart-delta").value = attrs.delta || "+78% past 6m";
      document.getElementById("inp-starchart-period").value = attrs.period || "6M";
      document.getElementById("chk-starchart-autofetch").checked = (attrs.auto_fetch === "true" || attrs.auto_fetch === "1");

      // 17. Profile
      document.getElementById("inp-profile-name").value = attrs.name || "ALEX DEVELOPER";
      document.getElementById("inp-profile-role").value = attrs.role || "FULLSTACK & SYSTEMS ARCHITECT";
      document.getElementById("inp-profile-bio").value = attrs.bio || "Building high-performance runtimes and resilient developer tooling.";
      document.getElementById("inp-profile-status").value = attrs.status || "AVAILABLE FOR HIRE";
      document.getElementById("inp-profile-location").value = attrs.location || "REMOTE // UTC+3";
      document.getElementById("inp-profile-badge").value = attrs.badge || attrs.badges || "LEVEL_99";
      document.getElementById("inp-profile-username").value = attrs.username || attrs.user || "";
      document.getElementById("chk-profile-autofetch").checked = (attrs.auto_fetch === "true" || attrs.auto_fetch === "1");

      // Generic container body
      document.getElementById("inp-body").value = blk.body || "";

      // Extended Tier-1 & Tier-2 inspector
      populateExtendedInspector(blk.type, attrs);

      highlightBlockInPreview(blk.id);
      updateContextualVisibility();
      renderCurrentBlock();
    }

    const EXTENDED_TYPES = [
      "filetree", "features", "bento", "flow", "architecture", "benchmark",
      "comparison", "repocard", "langs", "github-stats", "github_stats",
      "heatmap", "mockup", "showcase", "navbar", "badges", "steps"
    ];

    const EXTENDED_FIELD_CONFIG = {
      filetree: { section: "2. PROJECT FILE TREE", title: "Title", titleAttr: "title", subtitle: "Scan Path (optional)", subtitleAttr: "path", items: "Highlight (CSV)", itemsAttr: "highlight", num: "Depth", numAttr: "depth", numDef: "2" },
      features: { section: "2. FEATURE BENTO GRID", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", num: "Columns", numAttr: "columns", numDef: "3" },
      bento: { section: "2. FEATURE BENTO GRID", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", num: "Columns", numAttr: "columns", numDef: "3" },
      flow: { section: "2. ARCHITECTURE / FLOW", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", layout: ["pipeline", "layers"], layoutAttr: "layout", layoutLabel: "Layout" },
      architecture: { section: "2. ARCHITECTURE / FLOW", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", layout: ["pipeline", "layers"], layoutAttr: "layout", layoutLabel: "Layout" },
      benchmark: { section: "2. BENCHMARK BAR CHART", title: "Title", titleAttr: "title", subtitle: "Caption", subtitleAttr: "caption", unit: "Unit", unitAttr: "unit" },
      comparison: { section: "2. COMPARISON MATRIX", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", items: "Columns (CSV, * highlights)", itemsAttr: "columns" },
      repocard: { section: "2. REPO SHOWCASE CARDS", items: "Repos (CSV owner/repo)", itemsAttr: "repos", num: "Columns", numAttr: "columns", numDef: "2", autofetch: true, clickable: true },
      langs: { section: "2. LANGUAGE BREAKDOWN BAR", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", items: "Items (Python:64,TS:22,...)", itemsAttr: "items", repo: true, num: "Limit", numAttr: "limit", numDef: "6", autofetch: true },
      "github-stats": { section: "2. GITHUB ACCOUNT STATS", title: "Title", titleAttr: "title", subtitle: "Rank Override (optional)", subtitleAttr: "rank", username: true, autofetch: true },
      github_stats: { section: "2. GITHUB ACCOUNT STATS", title: "Title", titleAttr: "title", subtitle: "Rank Override (optional)", subtitleAttr: "rank", username: true, autofetch: true },
      heatmap: { section: "2. CONTRIBUTION HEATMAP", title: "Title", titleAttr: "title", username: true, num: "Weeks (12-52)", numAttr: "weeks", numDef: "26", autofetch: true },
      mockup: { section: "2. SCREENSHOT MOCKUP FRAME", title: "Window Title", titleAttr: "title", subtitle: "URL / Caption", subtitleAttr: "url", items: "Caption", itemsAttr: "caption", layout: ["browser", "terminal", "before-after"], layoutAttr: "type", layoutLabel: "Mockup Type" },
      showcase: { section: "2. SCREENSHOT MOCKUP FRAME", title: "Window Title", titleAttr: "title", subtitle: "URL / Caption", subtitleAttr: "url", items: "Caption", itemsAttr: "caption", layout: ["browser", "terminal", "before-after"], layoutAttr: "type", layoutLabel: "Mockup Type" },
      navbar: { section: "2. NAVIGATION / I18N BAR", items: "Items (Label*:href,...)", itemsAttr: "items", layout: ["links", "i18n"], layoutAttr: "type", layoutLabel: "Mode", clickable: true },
      badges: { section: "2. AUTO BADGE STRIP", items: "Items (stars,forks,k:v:url)", itemsAttr: "items", repo: true, autofetch: true, clickable: true },
      steps: { section: "2. QUICK START STEPPER", title: "Title", titleAttr: "title", subtitle: "Subtitle", subtitleAttr: "subtitle", layout: ["horizontal", "vertical"], layoutAttr: "layout", layoutLabel: "Layout" }
    };

    function configureExtendedInspectorUI(btype) {
      const cfg = EXTENDED_FIELD_CONFIG[btype];
      const sec = document.getElementById("section-extended");
      if (!sec) return;
      if (!cfg) {
        sec.style.display = "none";
        return;
      }
      sec.style.display = "flex";
      const setDisp = (id, show) => {
        const el = document.getElementById(id);
        if (el) el.style.display = show ? "" : "none";
      };
      document.getElementById("lbl-ext-section-title").innerText = cfg.section;
      setDisp("ext-row-title", !!cfg.title);
      if (cfg.title) document.getElementById("lbl-ext-title").innerText = cfg.title;
      setDisp("ext-row-subtitle", !!cfg.subtitle);
      if (cfg.subtitle) document.getElementById("lbl-ext-subtitle").innerText = cfg.subtitle;
      setDisp("ext-row-items", !!cfg.items);
      if (cfg.items) document.getElementById("lbl-ext-items").innerText = cfg.items;
      setDisp("ext-row-repo-user", !!(cfg.repo || cfg.username));
      setDisp("ext-col-repo", !!cfg.repo);
      setDisp("ext-col-username", !!cfg.username);
      setDisp("ext-row-layout-type", !!(cfg.layout || cfg.num || cfg.unit));
      setDisp("ext-col-layout", !!cfg.layout);
      if (cfg.layout) {
        document.getElementById("lbl-ext-layout").innerText = cfg.layoutLabel || "Layout";
        const sel = document.getElementById("sel-ext-layout");
        sel.innerHTML = cfg.layout.map(v => `<option value="${v}">${v}</option>`).join("");
      }
      setDisp("ext-col-num", !!cfg.num);
      if (cfg.num) document.getElementById("lbl-ext-num").innerText = cfg.num;
      setDisp("ext-col-unit", !!cfg.unit);
      if (cfg.unit) document.getElementById("lbl-ext-unit").innerText = cfg.unit;
      setDisp("ext-row-flags", !!(cfg.autofetch || cfg.clickable));
      setDisp("ext-col-autofetch", !!cfg.autofetch);
      setDisp("ext-col-clickable", !!cfg.clickable);
    }

    function populateExtendedInspector(btype, attrs) {
      const cfg = EXTENDED_FIELD_CONFIG[btype];
      if (!cfg) return;
      configureExtendedInspectorUI(btype);
      document.getElementById("inp-ext-title").value = (cfg.titleAttr && attrs[cfg.titleAttr]) || "";
      document.getElementById("inp-ext-subtitle").value = (cfg.subtitleAttr && attrs[cfg.subtitleAttr]) || "";
      document.getElementById("inp-ext-items").value = (cfg.itemsAttr && attrs[cfg.itemsAttr]) || "";
      document.getElementById("inp-ext-repo").value = attrs.repo || "";
      document.getElementById("inp-ext-username").value = attrs.username || attrs.user || "";
      if (cfg.layout && cfg.layoutAttr) {
        const val = attrs[cfg.layoutAttr] || cfg.layout[0];
        document.getElementById("sel-ext-layout").value = cfg.layout.includes(val) ? val : cfg.layout[0];
      }
      if (cfg.num && cfg.numAttr) {
        document.getElementById("inp-ext-num").value = attrs[cfg.numAttr] || cfg.numDef || "3";
      }
      if (cfg.unit && cfg.unitAttr) {
        document.getElementById("inp-ext-unit").value = attrs[cfg.unitAttr] || "";
      }
      document.getElementById("chk-ext-autofetch").checked = (attrs.auto_fetch === "true" || attrs.auto_fetch === "1");
      document.getElementById("chk-ext-clickable").checked = (attrs.clickable === "true" || attrs.clickable === "1" || (btype === "navbar" && attrs.clickable !== "false"));
    }

    function collectExtendedAttrs(btype) {
      const cfg = EXTENDED_FIELD_CONFIG[btype];
      const out = {};
      if (!cfg) return out;
      const t = document.getElementById("inp-ext-title").value.trim();
      const s = document.getElementById("inp-ext-subtitle").value.trim();
      const it = document.getElementById("inp-ext-items").value.trim();
      const r = document.getElementById("inp-ext-repo").value.trim();
      const u = document.getElementById("inp-ext-username").value.trim();
      const lay = document.getElementById("sel-ext-layout").value;
      const num = document.getElementById("inp-ext-num").value.trim();
      const unit = document.getElementById("inp-ext-unit").value.trim();
      if (cfg.titleAttr && t) out[cfg.titleAttr] = t;
      if (cfg.subtitleAttr && s) out[cfg.subtitleAttr] = s;
      if (cfg.itemsAttr && it) out[cfg.itemsAttr] = it;
      if (cfg.repo && r) out.repo = r;
      if (cfg.username && u) out.username = u;
      if (cfg.layoutAttr && lay) out[cfg.layoutAttr] = lay;
      if (cfg.numAttr && num) out[cfg.numAttr] = num;
      if (cfg.unitAttr && unit) out[cfg.unitAttr] = unit;
      if (cfg.autofetch && document.getElementById("chk-ext-autofetch").checked) out.auto_fetch = "true";
      if (cfg.clickable) {
        const ck = document.getElementById("chk-ext-clickable").checked;
        if (ck && btype !== "navbar") out.clickable = "true";
        if (!ck && btype === "navbar") out.clickable = "false";
      }
      return out;
    }

    function onTypeChange(resetValues = true) {
      const type = document.getElementById("sel-type").value;

      const sections = {
        header: document.getElementById("section-header"),
        timeline: document.getElementById("section-timeline"),
        window: document.getElementById("section-window"),
        terminal: document.getElementById("section-terminal"),
        quote: document.getElementById("section-quote"),
        chip: document.getElementById("section-chip"),
        metrics: document.getElementById("section-metrics"),
        progress: document.getElementById("section-progress"),
        techstack: document.getElementById("section-techstack"),
        callout: document.getElementById("section-callout"),
        frame: document.getElementById("section-frame"),
        divider: document.getElementById("section-divider"),
        splitter: document.getElementById("section-splitter"),
        footer: document.getElementById("section-footer"),
        social: document.getElementById("section-social"),
        starchart: document.getElementById("section-starchart"),
        profile: document.getElementById("section-profile"),
        body: document.getElementById("section-body")
      };

      for (let k in sections) {
        if (sections[k]) sections[k].style.display = "none";
      }

      if (sections[type]) {
        sections[type].style.display = "flex";
      }

      configureExtendedInspectorUI(type);

      // Container markdown body section
      if (["window", "terminal", "quote", "filetree", "features", "bento", "flow", "architecture", "benchmark", "comparison", "repocard", "steps", "mockup", "showcase"].includes(type)) {
        sections.body.style.display = "flex";
      }

      updateCharCounters();
      updateContextualVisibility();
      renderCurrentBlock();
    }

    function generateDirectiveCode() {
      const btype = document.getElementById("sel-type").value;
      const inheritTheme = document.getElementById("chk-inherit-theme").checked;

      let style = document.getElementById("sel-global-style").value;
      let theme = document.getElementById("sel-global-theme") ? document.getElementById("sel-global-theme").value : "cyberpunk";
      let preset = document.getElementById("sel-global-preset").value;
      let mode = document.getElementById("sel-global-mode").value;
      let isCustomColors = false;
      let prim = "";
      let acc = "";
      let tert = "";

      if (!inheritTheme) {
        style = document.getElementById("sel-style").value;
        theme = document.getElementById("sel-theme") ? document.getElementById("sel-theme").value : "cyberpunk";
        preset = document.getElementById("sel-preset").value;
        mode = document.getElementById("sel-mode").value;
        isCustomColors = document.getElementById("rad-custom").checked;
        if (isCustomColors) {
          prim = document.getElementById("inp-primary").value.trim();
          acc = document.getElementById("inp-accent").value.trim();
          tert = document.getElementById("inp-tertiary") ? document.getElementById("inp-tertiary").value.trim() : "";
        }
      }

      const origAttrs = (currentEditingBlockOriginal && currentEditingBlockOriginal.attrs) ? currentEditingBlockOriginal.attrs : {};

      let opening = `<!-- pixel-kit:${btype}`;
      if (!inheritTheme) {
        if (style) opening += ` style="${style}"`;
        if (theme) opening += ` theme="${theme}"`;
        if (preset) opening += ` preset="${preset}"`;
        if (mode && mode !== "auto") opening += ` mode="${mode}"`;
        if (isCustomColors && prim) opening += ` primary="${prim}"`;
        if (isCustomColors && acc) opening += ` accent="${acc}"`;
        if (isCustomColors && tert) opening += ` tertiary="${tert}"`;
      }

      let innerBody = "";

      if (btype === "header") {
        const title = document.getElementById("inp-title").value.trim();
        const sub = document.getElementById("inp-subtitle").value.trim();
        const tag = document.getElementById("inp-tag").value.trim();
        const s1 = document.getElementById("inp-spec1").value.trim();
        const s2 = document.getElementById("inp-spec2").value.trim();
        const s3 = document.getElementById("inp-spec3").value.trim();
        const tUrl = document.getElementById("inp-tag-url").value.trim();
        const cUrl = document.getElementById("inp-close-url").value.trim();
        const compact = document.getElementById("chk-compact").checked;

        if (title) opening += ` title="${title}"`;
        if (sub) opening += ` subtitle="${sub}"`;
        if (tag) opening += ` tag="${tag}"`;
        if (!compact && s1) opening += ` spec1="${s1}"`;
        if (!compact && s2) opening += ` spec2="${s2}"`;
        if (!compact && s3) opening += ` spec3="${s3}"`;
        if (tUrl) opening += ` tag_url="${tUrl}"`;
        if (cUrl) opening += ` close_url="${cUrl}"`;
        if (compact) opening += ` compact="true"`;
      } else if (btype === "timeline") {
        innerBody = document.getElementById("inp-timeline-milestones").value.trim();
      } else if (btype === "window") {
        const title = document.getElementById("inp-window-title").value.trim();
        const tag = document.getElementById("inp-window-tag").value.trim();
        const tUrl = document.getElementById("inp-window-tag-url").value.trim();
        const cUrl = document.getElementById("inp-window-close-url").value.trim();
        if (title) opening += ` title="${title}"`;
        if (tag) opening += ` tag="${tag}"`;
        if (tUrl) opening += ` tag_url="${tUrl}"`;
        if (cUrl) opening += ` close_url="${cUrl}"`;
        innerBody = document.getElementById("inp-body").value;
      } else if (btype === "terminal") {
        const title = document.getElementById("inp-terminal-title").value.trim();
        const state = document.getElementById("sel-terminal-state").value;
        if (title) opening += ` title="${title}"`;
        if (state) opening += ` state="${state}"`;
        innerBody = document.getElementById("inp-body").value;
      } else if (btype === "quote") {
        const title = document.getElementById("inp-quote-title").value.trim();
        const sub = document.getElementById("inp-quote-sub").value.trim();
        const badge = document.getElementById("sel-quote-badge").value;
        const isCustomBadge = document.getElementById("chk-quote-custom-badge").checked;
        const bCol = document.getElementById("inp-quote-badge-color").value.trim();
        if (title) opening += ` title="${title}"`;
        if (sub) opening += ` subtitle="${sub}"`;
        if (badge) opening += ` badge="${badge}"`;
        if (isCustomBadge && bCol) opening += ` badge_color="${bCol}"`;
        innerBody = document.getElementById("inp-body").value;
      } else if (btype === "chip") {
        const text = document.getElementById("inp-chip-text").value.trim();
        const ctype = document.getElementById("sel-chip-type").value;
        const decay = document.getElementById("sel-decay-dir").value;
        const gh = document.getElementById("sel-chip-gh").value;
        const repo = document.getElementById("inp-chip-repo").value.trim();
        const w = document.getElementById("inp-chip-width").value.trim();
        const url = document.getElementById("inp-chip-url").value.trim();

        if (text) opening += ` text="${text}"`;
        if (ctype && ctype !== "closed") opening += ` type="${ctype}"`;
        if (ctype === "decay" && decay && decay !== "right") opening += ` decay_dir="${decay}"`;
        if (gh) opening += ` github="${gh}"`;
        if (gh && repo) opening += ` repo="${repo}"`;
        if (w) opening += ` width="${w}"`;
        if (url) opening += ` url="${url}"`;
      } else if (btype === "metrics") {
        const items = document.getElementById("inp-metrics-items").value.trim();
        const lbl = document.getElementById("inp-metrics-label").value.trim();
        const val = document.getElementById("inp-metrics-val").value.trim();
        const delta = document.getElementById("inp-metrics-delta").value.trim();
        const st = document.getElementById("inp-metrics-status").value.trim();

        if (items.includes("\n") || items.startsWith("-")) {
          innerBody = items;
        } else if (items) {
          opening += ` items="${items}"`;
        } else {
          if (lbl) opening += ` label="${lbl}"`;
          if (val) opening += ` value="${val}"`;
          if (delta) opening += ` delta="${delta}"`;
          if (st) opening += ` status="${st}"`;
        }
      } else if (btype === "progress") {
        const val = document.getElementById("inp-progress-val").value;
        const lbl = document.getElementById("inp-progress-label").value.trim();
        const sub = document.getElementById("inp-progress-sub").value.trim();
        opening += ` value="${val}" label="${lbl}"`;
        if (sub) opening += ` sub="${sub}"`;
      } else if (btype === "techstack") {
        const items = document.getElementById("inp-techstack-items").value.trim();
        const cols = document.getElementById("inp-techstack-cols").value.trim();
        opening += ` items="${items}" columns="${cols}"`;
      } else if (btype === "callout") {
        const ctype = document.getElementById("sel-callout-type").value;
        const title = document.getElementById("inp-callout-title").value.trim();
        const sub = document.getElementById("inp-callout-sub").value.trim();
        const quote = document.getElementById("chk-callout-quote").checked;
        const isCustomBadge = document.getElementById("chk-callout-custom-badge").checked;
        const bCol = document.getElementById("inp-callout-badge-color").value.trim();
        opening += ` type="${ctype}" title="${title}"`;
        if (sub) opening += ` subtitle="${sub}"`;
        if (quote) opening += ` quote="true"`;
        if (isCustomBadge && bCol) opening += ` badge_color="${bCol}"`;
      } else if (btype === "frame") {
        const ftype = document.getElementById("sel-frame-type").value;
        const title = document.getElementById("inp-frame-title").value.trim();
        const tag = document.getElementById("inp-frame-tag").value.trim();
        const tUrl = document.getElementById("inp-frame-tag-url").value.trim();
        const cUrl = document.getElementById("inp-frame-close-url").value.trim();
        if (ftype === "bottom") {
          opening += ` type="bottom"`;
          if (cUrl) opening += ` close_url="${cUrl}"`;
        } else {
          opening += ` type="top" title="${title}" tag="${tag}"`;
          if (tUrl) opening += ` tag_url="${tUrl}"`;
          if (cUrl) opening += ` close_url="${cUrl}"`;
        }
      } else if (btype === "splitter") {
        const lbl = document.getElementById("inp-splitter-label").value.trim();
        opening += ` label="${lbl}"`;
      } else if (btype === "footer") {
        const st = document.getElementById("inp-footer-status").value.trim();
        const nav = document.getElementById("inp-footer-nav").value.trim();
        const sub = document.getElementById("inp-footer-sub").value.trim();
        opening += ` status="${st}" nav="${nav}"`;
        if (sub) opening += ` sub="${sub}"`;
      } else if (btype === "social") {
        const title = document.getElementById("inp-social-title").value.trim();
        const sub = document.getElementById("inp-social-sub").value.trim();
        const repo = document.getElementById("inp-social-repo").value.trim();
        const tags = document.getElementById("inp-social-tags").value.trim();
        opening += ` title="${title}" subtitle="${sub}" repo="${repo}" tags="${tags}"`;
      } else if (btype === "starchart") {
        const repo = document.getElementById("inp-starchart-repo").value.trim() || "Kazinagg/readme-kit";
        const title = document.getElementById("inp-starchart-title").value.trim() || "STAR GROWTH TRAJECTORY";
        const points = document.getElementById("inp-starchart-points").value.trim();
        const current = document.getElementById("inp-starchart-current").value.trim();
        const delta = document.getElementById("inp-starchart-delta").value.trim();
        const period = document.getElementById("inp-starchart-period").value.trim();
        const autoFetch = document.getElementById("chk-starchart-autofetch").checked;
        opening += ` repo="${repo}" title="${title}"`;
        if (points) opening += ` points="${points}"`;
        if (current) opening += ` current="${current}"`;
        if (delta) opening += ` delta="${delta}"`;
        if (period) opening += ` period="${period}"`;
        if (autoFetch) opening += ` auto_fetch="true"`;
      } else if (btype === "profile") {
        const name = document.getElementById("inp-profile-name").value.trim() || "ALEX DEVELOPER";
        const role = document.getElementById("inp-profile-role").value.trim() || "FULLSTACK & SYSTEMS ARCHITECT";
        const bio = document.getElementById("inp-profile-bio").value.trim();
        const status = document.getElementById("inp-profile-status").value.trim();
        const loc = document.getElementById("inp-profile-location").value.trim();
        const badge = document.getElementById("inp-profile-badge").value.trim();
        const username = document.getElementById("inp-profile-username").value.trim();
        const autoFetch = document.getElementById("chk-profile-autofetch").checked;
        opening += ` name="${name}" role="${role}"`;
        if (bio) opening += ` bio="${bio}"`;
        if (status) opening += ` status="${status}"`;
        if (loc) opening += ` location="${loc}"`;
        if (badge) opening += ` badge="${badge}"`;
        if (username) opening += ` username="${username}"`;
        if (autoFetch) opening += ` auto_fetch="true"`;
      } else if (EXTENDED_TYPES.includes(btype)) {
        const skipKeys = new Set(["style", "theme", "preset", "mode", "primary", "accent", "tertiary", "out"]);
        const merged = Object.assign({}, origAttrs, collectExtendedAttrs(btype));
        for (const [k, v] of Object.entries(merged)) {
          if (!skipKeys.has(k) && v !== undefined && v !== "") {
            opening += ` ${k}="${v}"`;
          }
        }
      }

      if (origAttrs.out) opening += ` out="${origAttrs.out}"`;
      opening += ` -->`;

      const isContainerType = (
        btype === "window" || btype === "terminal" || btype === "quote" || btype === "timeline" || btype === "steps" ||
        ((btype === "metrics" || ["filetree", "features", "bento", "flow", "architecture", "benchmark", "comparison", "repocard", "mockup", "showcase"].includes(btype)) && innerBody)
      );
      if (isContainerType) {
        return `${opening}\n${innerBody}\n<!-- /pixel-kit:${btype} -->`;
      }
      return opening;
    }

    function onRawDirectiveManualEdit() {
      if (isParsingRaw) return;
      const raw = document.getElementById("txt-raw-directive").value;
      const m = raw.match(/<!--\s*(?:pixel-kit|readme-kit):([a-zA-Z0-9_\-]+)\b([\s\S]*?)-->/i);
      if (!m) return;

      isParsingRaw = true;
      try {
        const btype = m[1].toLowerCase();
        const attrStr = m[2];
        const selType = document.getElementById("sel-type");
        if (editorMode === "insert" && selType.querySelector(`option[value="${btype}"]`)) {
          selType.value = btype;
          onTypeChange(false);
        }

        const attrRegex = /([\w\-]+)=(?:"([^"]*)"|'([^']*)'|([^\s>]+))/g;
        let match;
        const parsed = {};
        while ((match = attrRegex.exec(attrStr)) !== null) {
          const key = match[1].toLowerCase();
          const val = match[2] !== undefined ? match[2] : (match[3] !== undefined ? match[3] : match[4]);
          parsed[key] = val;
        }

        const hasCustom = parsed.style || parsed.theme || parsed.preset || parsed.primary || parsed.accent;
        document.getElementById("chk-inherit-theme").checked = !hasCustom;
        onInheritThemeToggle();

        const resolved = getStyleAndThemeForPreset(parsed.preset);
        const blockStyle = parsed.style || resolved.style || "pixel";
        const blockTheme = parsed.theme || resolved.theme || "cyberpunk";

        const selStyle = document.getElementById("sel-style");
        if (selStyle) selStyle.value = blockStyle;
        const selTheme = document.getElementById("sel-theme");
        if (selTheme) updateThemeOptions(selTheme, blockStyle, blockTheme);
        const selPreset = document.getElementById("sel-preset");
        if (selPreset) {
          updatePresetOptions(selPreset, blockTheme, false, parsed.preset);
        }
        if (parsed.mode) document.getElementById("sel-mode").value = parsed.mode;
        if (parsed.primary || parsed.accent) {
          document.getElementById("rad-custom").checked = true;
          document.getElementById("row-custom-colors").style.opacity = "1";
          document.getElementById("row-custom-colors").style.pointerEvents = "auto";
          if (parsed.primary) {
            document.getElementById("inp-primary").value = parsed.primary;
            if (/^#[0-9A-Fa-f]{6}$/.test(parsed.primary)) document.getElementById("picker-primary").value = parsed.primary;
          }
          if (parsed.accent) {
            document.getElementById("inp-accent").value = parsed.accent;
            if (/^#[0-9A-Fa-f]{6}$/.test(parsed.accent)) document.getElementById("picker-accent").value = parsed.accent;
          }
        }

        if (parsed.title) document.getElementById("inp-title").value = parsed.title;
        if (parsed.subtitle) document.getElementById("inp-subtitle").value = parsed.subtitle;
        if (parsed.tag) document.getElementById("inp-tag").value = parsed.tag;
        if (parsed.spec1) document.getElementById("inp-spec1").value = parsed.spec1;
        if (parsed.spec2) document.getElementById("inp-spec2").value = parsed.spec2;
        if (parsed.spec3) document.getElementById("inp-spec3").value = parsed.spec3;
        if (parsed.compact !== undefined) document.getElementById("chk-compact").checked = (parsed.compact === "true" || parsed.compact === "1");
        if (btype === "starchart") {
          if (parsed.repo) document.getElementById("inp-starchart-repo").value = parsed.repo;
          if (parsed.title) document.getElementById("inp-starchart-title").value = parsed.title;
          if (parsed.points) document.getElementById("inp-starchart-points").value = parsed.points;
          if (parsed.current) document.getElementById("inp-starchart-current").value = parsed.current;
          if (parsed.delta) document.getElementById("inp-starchart-delta").value = parsed.delta;
          if (parsed.period) document.getElementById("inp-starchart-period").value = parsed.period;
        } else if (btype === "profile") {
          if (parsed.name) document.getElementById("inp-profile-name").value = parsed.name;
          if (parsed.role) document.getElementById("inp-profile-role").value = parsed.role;
          if (parsed.bio) document.getElementById("inp-profile-bio").value = parsed.bio;
          if (parsed.status) document.getElementById("inp-profile-status").value = parsed.status;
          if (parsed.location) document.getElementById("inp-profile-location").value = parsed.location;
          if (parsed.badge || parsed.badges) document.getElementById("inp-profile-badge").value = parsed.badge || parsed.badges;
        }

        updateCharCounters();
        updateContextualVisibility();
        renderCurrentBlock(false);
      } finally {
        isParsingRaw = false;
      }
    }

    function updateCharCounters() {
      const title = document.getElementById("inp-title").value || "";
      const sub = document.getElementById("inp-subtitle").value || "";
      const s1 = document.getElementById("inp-spec1").value || "";
      const s2 = document.getElementById("inp-spec2").value || "";
      const s3 = document.getElementById("inp-spec3").value || "";

      const bTitle = document.getElementById("badge-title-budget");
      const bSub = document.getElementById("badge-sub-budget");
      const bS1 = document.getElementById("badge-spec1-budget");
      const bS2 = document.getElementById("badge-spec2-budget");
      const bS3 = document.getElementById("badge-spec3-budget");

      if (bTitle) {
        const len = title.length;
        bTitle.innerText = `${len} chars`;
        bTitle.className = "char-badge " + (len <= 14 ? "badge-optimal" : (len <= 20 ? "badge-warning" : "badge-danger"));
      }
      if (bSub) {
        const len = sub.length;
        bSub.innerText = `${len} chars`;
        bSub.className = "char-badge " + (len <= 45 ? "badge-optimal" : "badge-warning");
      }
      if (bS1) {
        const len = s1.length;
        bS1.innerText = `${len} chars`;
        bS1.className = "char-badge " + (len <= 32 ? "badge-optimal" : "badge-warning");
      }
      if (bS2) {
        const len = s2.length;
        bS2.innerText = `${len} chars`;
        bS2.className = "char-badge " + (len <= 32 ? "badge-optimal" : "badge-warning");
      }
      if (bS3) {
        const len = s3.length;
        bS3.innerText = `${len} chars`;
        bS3.className = "char-badge " + (len <= 32 ? "badge-optimal" : "badge-warning");
      }
    }

    function debounceRender() {
      updateCharCounters();
      if (!isParsingRaw) {
        const rawCode = generateDirectiveCode();
        document.getElementById("txt-raw-directive").value = rawCode;
      }
      clearTimeout(renderTimer);
      renderTimer = setTimeout(renderCurrentBlock, 60);
    }

    async function renderCurrentBlock(updateRaw = true) {
      const t0 = performance.now();
      const btype = document.getElementById("sel-type").value;
      const inheritTheme = document.getElementById("chk-inherit-theme").checked;

      let style = document.getElementById("sel-global-style").value;
      let theme = document.getElementById("sel-global-theme") ? document.getElementById("sel-global-theme").value : "cyberpunk";
      let preset = document.getElementById("sel-global-preset").value;
      let mode = document.getElementById("sel-global-mode").value;
      let prim = "";
      let acc = "";
      let tert = "";

      if (!inheritTheme) {
        style = document.getElementById("sel-style").value;
        theme = document.getElementById("sel-theme") ? document.getElementById("sel-theme").value : "cyberpunk";
        preset = document.getElementById("sel-preset").value;
        mode = document.getElementById("sel-mode").value;
        if (document.getElementById("rad-custom").checked) {
          prim = document.getElementById("inp-primary").value.trim();
          acc = document.getElementById("inp-accent").value.trim();
          tert = document.getElementById("inp-tertiary") ? document.getElementById("inp-tertiary").value.trim() : "";
        }
      }

      // If mode is auto, force the current preview theme mode so the user sees the SVG in chosen theme
      let effectiveRenderMode = mode;
      if (mode === "auto") {
        effectiveRenderMode = activePreviewTheme;
      }

      if (updateRaw && !isParsingRaw) {
        const rawCode = generateDirectiveCode();
        document.getElementById("txt-raw-directive").value = rawCode;
      }

      const params = new URLSearchParams({
        block_type: btype,
        style: style,
        theme: theme,
        preset: preset,
        mode: effectiveRenderMode
      });
      if (prim) params.set("primary", prim);
      if (acc) params.set("accent", acc);
      if (tert) params.set("tertiary", tert);

      if (btype === "header") {
        params.set("title", document.getElementById("inp-title").value);
        params.set("subtitle", document.getElementById("inp-subtitle").value);
        params.set("tag", document.getElementById("inp-tag").value);
        params.set("spec1", document.getElementById("inp-spec1").value);
        params.set("spec2", document.getElementById("inp-spec2").value);
        params.set("spec3", document.getElementById("inp-spec3").value);
        params.set("tag_url", document.getElementById("inp-tag-url").value);
        params.set("close_url", document.getElementById("inp-close-url").value);
        params.set("compact", document.getElementById("chk-compact").checked ? "true" : "false");
      } else if (btype === "timeline") {
        params.set("body", document.getElementById("inp-timeline-milestones").value);
      } else if (btype === "window") {
        params.set("title", document.getElementById("inp-window-title").value);
        params.set("tag", document.getElementById("inp-window-tag").value);
      } else if (btype === "terminal") {
        params.set("title", document.getElementById("inp-terminal-title").value);
      } else if (btype === "quote") {
        params.set("title", document.getElementById("inp-quote-title").value);
        params.set("subtitle", document.getElementById("inp-quote-sub").value);
        const qBadge = document.getElementById("sel-quote-badge").value;
        params.set("badge", qBadge);
        if (document.getElementById("chk-quote-custom-badge").checked) {
          const bCol = document.getElementById("inp-quote-badge-color").value.trim();
          if (bCol) params.set("badge_color", bCol);
        } else if (GITHUB_ALERT_COLORS[qBadge.toUpperCase()]) {
          params.set("badge_color", GITHUB_ALERT_COLORS[qBadge.toUpperCase()]);
        }
      } else if (btype === "chip") {
        params.set("title", document.getElementById("inp-chip-text").value);
        params.set("type", document.getElementById("sel-chip-type").value);
        params.set("decay_dir", document.getElementById("sel-decay-dir").value);
        params.set("github", document.getElementById("sel-chip-gh").value);
        params.set("repo", document.getElementById("inp-chip-repo").value);
        params.set("width", document.getElementById("inp-chip-width").value);
      } else if (btype === "metrics") {
        params.set("items", document.getElementById("inp-metrics-items").value);
        params.set("title", document.getElementById("inp-metrics-label").value);
        params.set("subtitle", document.getElementById("inp-metrics-val").value);
        params.set("delta", document.getElementById("inp-metrics-delta").value);
        params.set("status", document.getElementById("inp-metrics-status").value);
      } else if (btype === "progress") {
        params.set("value", document.getElementById("inp-progress-val").value);
        params.set("title", document.getElementById("inp-progress-label").value);
        params.set("sub", document.getElementById("inp-progress-sub").value);
      } else if (btype === "techstack") {
        params.set("items", document.getElementById("inp-techstack-items").value);
        params.set("columns", document.getElementById("inp-techstack-cols").value);
      } else if (btype === "callout") {
        const cType = document.getElementById("sel-callout-type").value;
        params.set("type", cType);
        params.set("title", document.getElementById("inp-callout-title").value);
        params.set("subtitle", document.getElementById("inp-callout-sub").value);
        params.set("quote", document.getElementById("chk-callout-quote").checked ? "true" : "false");
        if (document.getElementById("chk-callout-custom-badge").checked) {
          const bCol = document.getElementById("inp-callout-badge-color").value.trim();
          if (bCol) params.set("badge_color", bCol);
        } else if (GITHUB_ALERT_COLORS[cType.toUpperCase()]) {
          params.set("badge_color", GITHUB_ALERT_COLORS[cType.toUpperCase()]);
        }
      } else if (btype === "frame") {
        params.set("type", document.getElementById("sel-frame-type").value);
        params.set("title", document.getElementById("inp-frame-title").value);
        params.set("tag", document.getElementById("inp-frame-tag").value);
        params.set("tag_url", document.getElementById("inp-frame-tag-url").value);
        params.set("close_url", document.getElementById("inp-frame-close-url").value);
      } else if (btype === "splitter") {
        params.set("title", document.getElementById("inp-splitter-label").value);
      } else if (btype === "footer") {
        params.set("status", document.getElementById("inp-footer-status").value);
        params.set("nav", document.getElementById("inp-footer-nav").value);
        params.set("sub", document.getElementById("inp-footer-sub").value);
      } else if (btype === "social") {
        params.set("title", document.getElementById("inp-social-title").value);
        params.set("subtitle", document.getElementById("inp-social-sub").value);
        params.set("repo", document.getElementById("inp-social-repo").value);
        params.set("tags", document.getElementById("inp-social-tags").value);
      } else if (btype === "starchart") {
        params.set("repo", document.getElementById("inp-starchart-repo").value.trim() || "Kazinagg/readme-kit");
        params.set("title", document.getElementById("inp-starchart-title").value.trim() || "STAR GROWTH TRAJECTORY");
        params.set("points", document.getElementById("inp-starchart-points").value.trim() || "15,65,190,480,950,1650");
        params.set("current", document.getElementById("inp-starchart-current").value.trim() || "1,650");
        params.set("delta", document.getElementById("inp-starchart-delta").value.trim() || "+78% past 6m");
        params.set("period", document.getElementById("inp-starchart-period").value.trim() || "6M");
      } else if (btype === "profile") {
        params.set("name", document.getElementById("inp-profile-name").value.trim() || "ALEX DEVELOPER");
        params.set("role", document.getElementById("inp-profile-role").value.trim() || "FULLSTACK & SYSTEMS ARCHITECT");
        params.set("bio", document.getElementById("inp-profile-bio").value.trim() || "Building high-performance runtimes and resilient developer tooling.");
        params.set("status", document.getElementById("inp-profile-status").value.trim() || "AVAILABLE FOR HIRE");
        params.set("location", document.getElementById("inp-profile-location").value.trim() || "REMOTE // UTC+3");
        params.set("badge", document.getElementById("inp-profile-badge").value.trim() || "LEVEL_99");
      } else if (EXTENDED_TYPES.includes(btype)) {
        const bodyEl = document.getElementById("inp-body");
        if (bodyEl && bodyEl.value.trim()) params.set("body", bodyEl.value);
        const origAttrs = (currentEditingBlockOriginal && currentEditingBlockOriginal.attrs) ? currentEditingBlockOriginal.attrs : {};
        const merged = Object.assign({}, origAttrs, collectExtendedAttrs(btype));
        for (const [k, v] of Object.entries(merged)) {
          if (v !== undefined && v !== "") params.set(k, v);
        }
      }

      try {
        const resp = await window.studioFetch(`/api/render?${params.toString()}`);
        if (resp.ok) {
          const svgText = await resp.text();
          lastRenderedSvgText = svgText;
          const mount = document.getElementById("svg-render-mount");
          // Use Shadow DOM to prevent any <style>:root in SVG from leaking into Studio UI
          if (!mount.shadowRoot) {
            mount.attachShadow({ mode: "open" });
          }
          mount.shadowRoot.innerHTML = svgText;
          const dt = Math.round(performance.now() - t0);
          document.getElementById("render-latency").innerText = `${dt}ms`;
        }
      } catch (err) {
        console.error("Render block error:", err);
      }
    }

    async function saveExistingBlockChanges() {
      if (currentEditingBlockId === null) {
        alert("No block selected to update.");
        return;
      }
      const newRaw = document.getElementById("txt-raw-directive").value.trim() || generateDirectiveCode();
      try {
        const resp = await window.studioFetch("/api/template/update_block", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            id: currentEditingBlockId,
            directive_raw: newRaw
          })
        });
        if (resp.ok) {
          flashNotification("[OK] BLOCK SAVED & RECOMPILED", "var(--studio-green)");
          markDraftDirty();
          const keepId = currentEditingBlockId;
          await loadTemplateBlocks(keepId);
          await loadCompiledPreview();
          highlightBlockInPreview(keepId);
        } else {
          const err = await resp.text();
          alert("Failed to update block: " + err);
        }
      } catch (e) {
        alert("Error saving block: " + e);
      }
    }

    async function executeInsertBlock() {
      const newRaw = document.getElementById("txt-raw-directive").value.trim() || generateDirectiveCode();
      try {
        const resp = await window.studioFetch("/api/template/insert_block", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            after_id: targetInsertAfterId,
            directive_raw: newRaw
          })
        });
        if (resp.ok) {
          flashNotification("[OK] NEW BLOCK INSERTED", "var(--studio-green)");
          markDraftDirty();
          switchEditorMode('edit');
          await loadTemplateBlocks();
          await loadCompiledPreview();
        } else {
          const err = await resp.text();
          alert("Failed to insert block: " + err);
        }
      } catch (e) {
        alert("Error inserting block: " + e);
      }
    }

    function confirmDeleteBlock(blockId, event) {
      if (event) event.stopPropagation();
      currentEditingBlockId = blockId;
      deleteExistingBlock();
    }

    async function deleteExistingBlock() {
      if (currentEditingBlockId === null) return;
      if (!confirm(`Delete block #${currentEditingBlockId} from template?`)) return;
      try {
        const resp = await window.studioFetch("/api/template/delete_block", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ id: currentEditingBlockId })
        });
        if (resp.ok) {
          flashNotification("[OK] BLOCK REMOVED", "var(--studio-amber)");
          markDraftDirty();
          currentEditingBlockId = null;
          currentEditingBlockOriginal = null;
          await loadTemplateBlocks(0);
          await loadCompiledPreview();
        } else {
          const err = await resp.text();
          alert("Failed to delete block: " + err);
        }
      } catch (e) {
        alert("Error deleting block: " + e);
      }
    }

    function copyDirective() {
      const code = document.getElementById("txt-raw-directive").value;
      navigator.clipboard.writeText(code).then(() => {
        flashNotification("[OK] COPIED TO CLIPBOARD", "var(--studio-cyan)");
      });
    }

    function flashNotification(text, color) {
      const s = document.getElementById("sse-status");
      if (s) {
        const oldText = s.innerText;
        const oldColor = s.style.color;
        s.innerText = text;
        s.style.color = color;
        setTimeout(() => {
          s.innerText = oldText;
          s.style.color = oldColor;
        }, 2500);
      }
    }

    async function pushReadmeToGit() {
      const btn = document.getElementById("btn-git-push");
      if (!btn) return;
      const originalText = btn.innerText;
      btn.disabled = true;
      btn.innerText = "[ PUSHING... ]";
      flashNotification("SYNCING README & PUSHING TO GIT...", "var(--studio-amber)");

      try {
        const resp = await window.studioFetch("/api/git/push_readme", {
          method: "POST",
          headers: { "Content-Type": "application/json" }
        });
        const data = await resp.json();
        if (resp.ok && data.ok) {
          flashNotification(data.committed ? "[OK] README PUSHED TO GITHUB" : "[OK] ALREADY UP TO DATE IN GIT", "var(--studio-green)");
          await loadCompiledPreview();
        } else {
          flashNotification("[ERR] PUSH FAILED: " + (data.error || "Unknown error"), "var(--studio-danger)");
          alert("Git Push Error: " + (data.error || "Failed to push to Git"));
        }
      } catch (err) {
        flashNotification("[ERR] NETWORK ERROR DURING PUSH", "var(--studio-danger)");
        alert("Network / Server error: " + err);
      } finally {
        btn.disabled = false;
        btn.innerText = originalText;
      }
    }

    async function loadCompiledPreview() {
      try {
        const resp = await window.studioFetch(`/api/preview?theme=${activePreviewTheme}&t=${Date.now()}`, { cache: "no-store" });
        if (resp.ok) {
          const data = await resp.json();
          const bustTimestamp = Date.now();
          const applyTheme = (htmlStr) => (htmlStr || "").replace(
            /(<img\b[^>]*?\bsrc=")([^"]+)(\")/gi,
            function(match, p1, p2, p3) {
              if (p2.startsWith("data:") || p2.startsWith("blob:")) {
                return match;
              }
              const cleanUrl = p2.split("?")[0];
              return `${p1}${cleanUrl}?theme=${activePreviewTheme}&t=${bustTimestamp}${p3}`;
            }
          );
          cachedEditHtml = applyTheme(data.html || "");
          cachedViewHtml = applyTheme(data.view_html || data.html || "");

          const previewArea = document.getElementById("readme-preview-content");
          if (previewArea) {
            if (currentStudioMode === "view") {
              previewArea.innerHTML = cachedViewHtml;
            } else {
              previewArea.innerHTML = cachedEditHtml;
            }
          }
          document.getElementById("template-filename").innerText = data.filename || "README.template.md";
          if (data.lines) document.getElementById("gh-stats-lines").innerText = `${data.lines} lines`;
          if (data.bytes) {
            const kb = (data.bytes / 1024).toFixed(1);
            document.getElementById("gh-stats-bytes").innerText = `${kb} KB`;
          }
          if (currentStudioMode !== "view" && currentEditingBlockId !== null) {
            highlightBlockInPreview(currentEditingBlockId);
          }
        }
      } catch (e) {
        console.error("Load preview error:", e);
      }
    }

    function attachPreviewClickInterceptor() {
      const container = document.getElementById("readme-preview-content");
      if (!container) return;
      container.addEventListener("click", function(e) {
        if (currentStudioMode === "view") return;
        const link = e.target.closest("a");
        if (link && !e.target.closest(".pk-block-hud-bar")) {
          e.preventDefault();
          e.stopPropagation();
        }
        const wrapper = e.target.closest(".pk-block-wrapper");
        if (wrapper && !e.target.closest(".pk-hud-actions")) {
          const blkId = parseInt(wrapper.getAttribute("data-pk-id"), 10);
          if (!isNaN(blkId)) {
            selectBlockFromPreview(blkId, e);
          }
        }
      });
    }

    let sseReloadTimer = null;
    function initSSE() {
      if (window.STUDIO_TRANSPORT && !window.STUDIO_TRANSPORT.supportsSSE) {
        const el = document.getElementById("sse-status");
        if (el) { el.innerText = "WASM ENGINE: ONLINE"; el.style.color = "var(--studio-green)"; }
        return;
      }
      if (sseSource) sseSource.close();
      sseSource = new EventSource("/events");
      sseSource.addEventListener("reload", () => {
        if (sseReloadTimer) clearTimeout(sseReloadTimer);
        sseReloadTimer = setTimeout(() => {
          loadTemplateBlocks(currentEditingBlockId);
          loadCompiledPreview();
        }, 200);
      });
      sseSource.onopen = () => {
        const el = document.getElementById("sse-status");
        if (el) { el.innerText = "HUD STUDIO SYNC: ONLINE"; el.style.color = "var(--studio-green)"; }
      };
      sseSource.onerror = () => {
        const el = document.getElementById("sse-status");
        if (el) { el.innerText = "HUD STUDIO SYNC: RECONNECTING..."; el.style.color = "var(--studio-amber)"; }
      };
    }

    // ==============================================================================
    // COMPONENT CATALOG & DRAG AND DROP
    // ==============================================================================
    const COMPONENT_CATALOG = [
      {
        id: "header",
        name: "Header Banner",
        category: "hero",
        catName: "Hero & Banners",
        desc: "Flagship master title banner with telemetry specs, status badge, and radar.",
        snippet: '<!-- readme-kit:header title="READMEKIT // STUDIO" subtitle="Universal Customization System for GitHub" tag="[V5.2]" spec1="PYTHON 3.10+" spec2="100% SVG" spec3="NOMINAL" -->'
      },
      {
        id: "window",
        name: "Window Frame Monolith",
        category: "containers",
        catName: "Containers",
        desc: "Seamless table container wrapper with 45° chamfers and status header.",
        snippet: '<!-- readme-kit:window title="CORE // ARCHITECTURE" tag="[SYS_LOG]" -->\n\n| MODULE | STATUS | DESCRIPTION |\n| :--- | :--- | :--- |\n| Core Runtime | Online | Standard library architecture |\n\n<!-- /readme-kit:window -->'
      },
      {
        id: "terminal",
        name: "Terminal Shell",
        category: "containers",
        catName: "Containers",
        desc: "Interactive details/summary terminal console for deployment commands and logs.",
        snippet: '<!-- readme-kit:terminal title="BASH // PRODUCTION_DEPLOY" state="open" -->\n\n```bash\n$ python -m generator.cli compile --clean-assets\n$ python -m unittest discover -s tests\n```\n\n<!-- /readme-kit:terminal -->'
      },
      {
        id: "frame",
        name: "Window Cap (Top/Bottom)",
        category: "containers",
        catName: "Containers",
        desc: "Standalone top or bottom cap plate for enclosing custom tables.",
        snippet: '<!-- readme-kit:frame type="top" title="SYSTEM.CORE" tag="[OPEN_HUD]" -->'
      },
      {
        id: "quote",
        name: "Architectural Quote",
        category: "content",
        catName: "Callouts & Content",
        desc: "Markdown-friendly quote box with 45° rail, dashed bottom, and alert badge.",
        snippet: '<!-- readme-kit:quote title="ARCHITECTURAL NOTICE" subtitle="Component standard guarantees deterministic SVG rendering across modes." badge="NOTE" -->\nDeterministic SVG assets compile cleanly into GitHub Dark and Light modes.\n<!-- /readme-kit:quote -->'
      },
      {
        id: "callout",
        name: "Alert Callout",
        category: "content",
        catName: "Callouts & Content",
        desc: "Autonomous alert card with GitHub standard alert levels (NOTE, TIP, WARNING).",
        snippet: '<!-- readme-kit:callout type="warning" title="SECURITY ADVISORY" subtitle="Update dependency versions to latest patch to ensure integrity." -->'
      },
      {
        id: "footer",
        name: "Closing Footer Plate",
        category: "navigation",
        catName: "Navigation",
        desc: "Monumental closing tray with session status, build info, and return-to-top button.",
        snippet: '<!-- readme-kit:footer status="SYSTEM NOMINAL // ALL TESTS GREEN" nav="BACK TO TOP [^]" sub="BUILD 7.2.0" -->'
      },
      {
        id: "divider",
        name: "Chapter Divider",
        category: "navigation",
        catName: "Navigation",
        desc: "Vector chapter boundary line with grid ornaments and style accents.",
        snippet: '<!-- readme-kit:divider -->'
      },
      {
        id: "splitter",
        name: "Sub-Module Splitter",
        category: "navigation",
        catName: "Navigation",
        desc: "In-window section splitter line with centered telemetry badge.",
        snippet: '<!-- readme-kit:splitter label="SECTION // TELEMETRY METRICS" -->'
      },
      {
        id: "chip",
        name: "Status Chip",
        category: "badges",
        catName: "Badges",
        desc: "Holographic status pill badge with decay grid or live GitHub telemetry.",
        snippet: '<!-- readme-kit:chip text="STATUS: 200 OK" type="decay" decay_dir="right" -->'
      },
      {
        id: "metrics",
        name: "Metrics KPI Row",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Modular 3-metric KPI dashboard card with sparkline and percentage deltas.",
        snippet: '<!-- readme-kit:metrics items="CORE UPTIME: 99.98% | LATENCY: 12ms | BUFFER: 256MB" -->'
      },
      {
        id: "progress",
        name: "Progress HUD Bar",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Multi-segment progress meter with percentage display and label.",
        snippet: '<!-- readme-kit:progress value="78" label="ENGINE CORE UPGRADE" sub="ACTIVE // 78% COMPLETE" -->'
      },
      {
        id: "techstack",
        name: "Tech Stack Matrix",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Visual tech stack badges matrix with crisp vector icons.",
        snippet: '<!-- readme-kit:techstack items="python,rust,typescript,docker,git" columns="5" -->'
      },
      {
        id: "timeline",
        name: "PCB Timeline / Roadmap",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Milestone board with circuit traces and chronological phases.",
        snippet: '<!-- readme-kit:timeline -->\n- title="ALPHA" date="2026-Q1" status="COMPLETED" desc="Core architecture and SVG engine"\n- title="BETA" date="2026-Q2" status="IN_PROGRESS" desc="Online Web Studio and CI launch"\n<!-- /readme-kit:timeline -->'
      },
      {
        id: "starchart",
        name: "Star Growth Chart",
        category: "social",
        catName: "Profiles & Social",
        desc: "Star history growth trend curve with coordinate grid, peaks, and gain metric.",
        snippet: '<!-- readme-kit:starchart repo="Kazinagg/readme-kit" title="STAR GROWTH TRAJECTORY" points="120,240,480,890,1450,2100" current="2,100" delta="+180% past 6m" period="6M" -->'
      },
      {
        id: "profile",
        name: "Profile Dossier Card",
        category: "social",
        catName: "Profiles & Social",
        desc: "Developer dossier profile card with cyber avatar, status LED, and tech badges.",
        snippet: '<!-- readme-kit:profile name="KAZINAGG" role="SENIOR SYSTEMS ARCHITECT" status="ONLINE" location="TOKYO / BERLIN" badge="CORE_DEV" bio="Architecting deterministic SVG graphics and resilient systems." -->'
      },
      {
        id: "social",
        name: "OpenGraph Social Card",
        category: "social",
        catName: "Profiles & Social",
        desc: "1280x640 OpenGraph social media preview banner with repo branding.",
        snippet: '<!-- readme-kit:social title="READMEKIT" subtitle="Universal Customization System for GitHub" repo="Kazinagg/readme-kit" tags="PYTHON,SVG,CYBERPUNK" -->'
      },
      {
        id: "filetree",
        name: "Project File Tree",
        category: "containers",
        catName: "Containers",
        desc: "Modern directory tree with icons, aligned comments, highlight rows, or local auto-scan.",
        snippet: '<!-- readme-kit:filetree style="modern" title="PROJECT STRUCTURE" -->\nreadme-kit/\n├── generator/        # Core SVG engine\n│   ├── components/   # Block renderers\n│   └── compiler.py   # Directive compiler *\n├── tests/            # Automated suites\n└── README.md\n<!-- /readme-kit:filetree -->'
      },
      {
        id: "features",
        name: "Feature Bento Grid",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Modern 1–4 column bento cards with icons, badges, and span='2' wide cards.",
        snippet: '<!-- readme-kit:features style="modern" columns="3" title="WHY READMEKIT" -->\n- icon="zap" title="Incremental Builds" desc="SHA-256 cache, 10–40 ms rebuilds" badge="FAST"\n- icon="shield" title="Zero Dependencies" desc="Pure Python stdlib runtime"\n- icon="layers" title="3 Styles × 5 Themes" desc="Pixel, Modern, and Sketch" highlight="true"\n<!-- /readme-kit:features -->'
      },
      {
        id: "flow",
        name: "Architecture / Flow",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Modern pipeline or layered architecture diagram with animated connectors.",
        snippet: '<!-- readme-kit:flow style="modern" layout="pipeline" title="BUILD PIPELINE" -->\n- label="Template" sub="README.template.md" icon="file"\n- label="Compiler" sub="directives → kwargs" icon="code" edge="parse"\n- label="SVG Engine" sub="style × theme" icon="layers" highlight="true"\n- label="README.md" sub="assets/generated" icon="check"\n<!-- /readme-kit:flow -->'
      },
      {
        id: "benchmark",
        name: "Benchmark Bar Chart",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Modern horizontal comparison bars with dashed grid and automatic speedup badge.",
        snippet: '<!-- readme-kit:benchmark style="modern" title="BUILD TIME (COLD)" unit="s" lower_is_better="true" -->\n- label="ReadmeKit" value="0.06" highlight="true"\n- label="Manual SVG" value="0.99"\n- label="Headless" value="1.90"\n- label="CI Full" value="4.63"\n<!-- /readme-kit:benchmark -->'
      },
      {
        id: "comparison",
        name: "Comparison Matrix",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Modern feature comparison table with highlighted column and status icons.",
        snippet: '<!-- readme-kit:comparison style="modern" title="HOW WE COMPARE" columns="ReadmeKit*,shields.io,readme-stats,Manual" -->\n- feature="Theme-aware SVG" values="yes,partial,yes,no"\n- feature="Zero external service" values="yes,no,no,yes"\n- feature="Cost" values="Free,Free,Free,Free"\n<!-- /readme-kit:comparison -->'
      },
      {
        id: "repocard",
        name: "Repo Showcase Cards",
        category: "social",
        catName: "Profiles & Social",
        desc: "GitHub pinned repository cards with language dots, stars, forks, and optional auto-fetch.",
        snippet: '<!-- readme-kit:repocard style="modern" columns="2" -->\n- repo="Kazinagg/readme-kit" desc="Modular SVG design system for GitHub READMEs." lang="Python" stars="1.6k" forks="142" license="MIT"\n- repo="astral-sh/uv" desc="An extremely fast Python package manager in Rust." lang="Rust" stars="45k" forks="1.2k" license="Apache-2.0"\n<!-- /readme-kit:repocard -->'
      },
      {
        id: "langs",
        name: "Language Breakdown Bar",
        category: "metrics",
        catName: "Metrics & Status",
        desc: "Segmented repository language bar with legend from GitHub API, local scan, or manual ratios.",
        snippet: '<!-- readme-kit:langs title="LANGUAGES" items="Python:64.2,TypeScript:21.5,CSS:8.8,HTML:5.5" -->'
      },
      {
        id: "github-stats",
        name: "GitHub Account Stats",
        category: "social",
        catName: "Profiles & Social",
        desc: "Static SVG replacement for github-readme-stats with rank ring and offline fallback.",
        snippet: '<!-- readme-kit:github-stats username="Kazinagg" title="GITHUB STATS" auto_fetch="true" -->'
      },
      {
        id: "heatmap",
        name: "Contribution Heatmap",
        category: "social",
        catName: "Profiles & Social",
        desc: "Weeks × 7 activity grid with month/day labels and Less→More legend.",
        snippet: '<!-- readme-kit:heatmap username="Kazinagg" title="CONTRIBUTION HEATMAP" weeks="26" -->'
      },
      {
        id: "mockup",
        name: "Screenshot Mockup Frame",
        category: "containers",
        catName: "Containers",
        desc: "Browser, terminal, Polaroid, or Before/After frame around screenshots or demos.",
        snippet: '<!-- readme-kit:mockup type="browser" url="https://app.example.com" image="docs/demo.png" caption="Live Studio Preview" -->'
      },
      {
        id: "navbar",
        name: "Navigation / i18n Bar",
        category: "badges",
        catName: "Navigation & Badges",
        desc: "Clickable quick-links anchor bar or i18n language switcher (* marks active).",
        snippet: '<!-- readme-kit:navbar items="Overview:#overview,Install:#install,Docs:https://example.com,FAQ:#faq" -->'
      },
      {
        id: "badges",
        name: "Auto Badge Strip",
        category: "badges",
        catName: "Navigation & Badges",
        desc: "Aligned strip of GitHub stats and custom badges with optional clickable output.",
        snippet: '<!-- readme-kit:badges repo="Kazinagg/readme-kit" items="stars,forks,version,license" clickable="true" -->'
      },
      {
        id: "steps",
        name: "Quick Start Stepper",
        category: "containers",
        catName: "Containers",
        desc: "Numbered horizontal or vertical setup steps with recessed command strips.",
        snippet: '<!-- readme-kit:steps layout="horizontal" title="QUICK START" -->\n- num="01" title="Install" cmd="pip install readme-kit"\n- num="02" title="Init" cmd="readme-kit init --type modern"\n- num="03" title="Compile" cmd="readme-kit compile README.template.md"\n<!-- /readme-kit:steps -->'
      }
    ];

    let activeCatalogCategory = "all";
    let catalogSearchQuery = "";
    let draggedBlockType = null;
    let draftIsDirty = false;

    function toggleCatalogSidebar() {
      const sidebar = document.getElementById("catalog-sidebar");
      const btn = document.getElementById("btn-toggle-catalog");
      if (!sidebar) return;
      sidebar.classList.toggle("collapsed");
      if (btn) btn.classList.toggle("active-btn", !sidebar.classList.contains("collapsed"));
    }

    // Backward-compatible alias
    function toggleCatalogDrawer() {
      toggleCatalogSidebar();
    }

    function getActiveThemeParams() {
      const selStyleBtn = document.querySelector(".style-switch-group .seg-btn.active");
      const style = selStyleBtn ? (selStyleBtn.id.replace("btn-top-style-", "") || "pixel") : "pixel";
      const selTheme = document.getElementById("top-nav-theme-select");
      const theme = selTheme ? selTheme.value : "cyberpunk";
      const selPreset = document.getElementById("top-nav-preset-select");
      const preset = selPreset ? selPreset.value : "cyberpunk";
      const selMode = document.getElementById("sel-global-mode");
      const mode = selMode ? selMode.value : "dark";
      const prim = (document.getElementById("inp-global-primary") || {}).value || "";
      const acc = (document.getElementById("inp-global-accent") || {}).value || "";
      const tert = (document.getElementById("inp-global-tertiary") || {}).value || "";
      return { style, theme, preset, mode, primary: prim, accent: acc, tertiary: tert };
    }

    function getBlockPreviewUrl(blockId, blockName) {
      const p = getActiveThemeParams();
      let effectiveMode = p.mode;
      if (p.mode === "auto") {
        let isLight = false;
        if (activePreviewTheme === "light") {
          isLight = true;
        } else if (activePreviewTheme === "sync") {
          isLight = (currentStudioThemeMode === "auto")
            ? studioSystemThemeMedia.matches
            : (currentStudioThemeMode === "light");
        }
        effectiveMode = isLight ? "light" : "dark";
      }
      let query = `block_type=${encodeURIComponent(blockId)}&style=${encodeURIComponent(p.style)}&theme=${encodeURIComponent(p.theme)}&preset=${encodeURIComponent(p.preset)}&mode=${encodeURIComponent(effectiveMode)}&width=280&title=${encodeURIComponent(blockName)}`;
      if (p.primary && /^#[0-9A-Fa-f]{6}$/.test(p.primary)) query += `&primary=${encodeURIComponent(p.primary)}`;
      if (p.accent && /^#[0-9A-Fa-f]{6}$/.test(p.accent)) query += `&accent=${encodeURIComponent(p.accent)}`;
      if (p.tertiary && /^#[0-9A-Fa-f]{6}$/.test(p.tertiary)) query += `&tertiary=${encodeURIComponent(p.tertiary)}`;
      return `/api/render?${query}`;
    }

    let catalogPreviewDebounce = null;
    function updateCatalogPreviews(immediate = false) {
      if (catalogPreviewDebounce) clearTimeout(catalogPreviewDebounce);
      if (immediate) {
        doUpdateCatalogPreviews();
      } else {
        catalogPreviewDebounce = setTimeout(doUpdateCatalogPreviews, 120);
      }
    }

    function doUpdateCatalogPreviews() {
      COMPONENT_CATALOG.forEach(b => {
        const img = document.getElementById(`cat-thumb-${b.id}`);
        if (img) {
          window.studioSetRenderImage(img, getBlockPreviewUrl(b.id, b.name));
        }
      });
    }

    function renderCatalogDrawer() {
      const listEl = document.getElementById("catalog-blocks-list");
      if (!listEl) return;
      const filtered = COMPONENT_CATALOG.filter(b => {
        const matchCat = activeCatalogCategory === "all" || b.category === activeCatalogCategory;
        const q = catalogSearchQuery.toLowerCase().trim();
        const matchSearch = !q || b.name.toLowerCase().includes(q) || b.id.toLowerCase().includes(q) || b.desc.toLowerCase().includes(q);
        return matchCat && matchSearch;
      });

      const badge = document.getElementById("catalog-count-badge");
      if (badge) badge.innerText = `${filtered.length} BLOCKS`;

      listEl.innerHTML = "";
      filtered.forEach(b => {
        const card = document.createElement("div");
        card.className = "catalog-card";
        card.setAttribute("draggable", "true");
        card.setAttribute("data-block-id", b.id);
        const thumbUrl = getBlockPreviewUrl(b.id, b.name);
        card.innerHTML = `
          <div class="catalog-card-header">
            <span class="catalog-card-name">
              <svg viewBox="0 0 16 16" width="12" height="12" fill="var(--studio-cyan)"><path d="M7.75 2a.75.75 0 0 1 .75.75V7h4.25a.75.75 0 0 1 0 1.5H8.5v4.25a.75.75 0 0 1-1.5 0V8.5H2.75a.75.75 0 0 1 0-1.5H7V2.75A.75.75 0 0 1 7.75 2Z"/></svg>
              ${b.name}
            </span>
            <span class="catalog-card-cat">${b.catName}</span>
          </div>
          <div class="catalog-card-desc">${b.desc}</div>
          <div class="${(activePreviewTheme === 'light' || (activePreviewTheme === 'sync' && ((currentStudioThemeMode === 'auto') ? studioSystemThemeMedia.matches : (currentStudioThemeMode === 'light')))) ? 'catalog-card-preview light-preview' : 'catalog-card-preview'}" title="Live SVG preview in active theme">
            <img id="cat-thumb-${b.id}" alt="${b.name}" loading="lazy" />
          </div>
          <div class="catalog-card-footer">
            <span class="catalog-card-pill">drag or click &rarr;</span>
            <button class="catalog-card-btn" onclick="insertBlockFromCatalog('${b.id}', -1, event)">+ Add</button>
          </div>
        `;
        card.addEventListener("dragstart", (e) => onBlockDragStart(e, b.id));
        card.addEventListener("dragend", onBlockDragEnd);
        listEl.appendChild(card);
        const imgEl = card.querySelector(`#cat-thumb-${b.id}`);
        if (imgEl) window.studioSetRenderImage(imgEl, thumbUrl);
      });
    }

    function updateStarterBanner(isStarter) {
      currentTemplateIsStarter = !!isStarter;
      const banner = document.getElementById("starter-readonly-banner");
      if (banner) {
        const showBanner = currentTemplateIsStarter && (!window.STUDIO_TRANSPORT || window.STUDIO_TRANSPORT.supportsDiskSave);
        banner.style.display = showBanner ? "flex" : "none";
      }
    }

    async function cloneCurrentStarterTemplate() {
      const sel = document.getElementById("sel-template-file");
      const src = sel ? sel.value : "";
      const suggested = src ? src.split("/").pop() : "CUSTOM.template.md";
      const dest = prompt("Enter destination filename in workspace root:", suggested);
      if (!dest) return;
      try {
        const resp = await window.studioFetch("/api/template/clone", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ src: src, dest: dest })
        });
        if (resp.ok) {
          const data = await resp.json();
          flashNotification(`[OK] CLONED TO ${data.template}`, "var(--studio-green)");
          clearDraftDirty();
          await fetchTemplatesList();
          await loadTemplateBlocks(0, true);
          await loadCompiledPreview();
        } else {
          alert("Clone failed: " + await resp.text());
        }
      } catch (err) {
        alert("Clone error: " + err);
      }
    }

    async function fetchTemplatesList() {
      const sel = document.getElementById("sel-template-file");
      if (!sel) return;
      try {
        const res = await window.studioFetch("/api/templates");
        if (!res.ok) return;
        const data = await res.json();
        sel.innerHTML = "";
        (data.templates || []).forEach(t => {
          const opt = document.createElement("option");
          opt.value = t.path;
          opt.textContent = t.name;
          if (t.is_active) opt.selected = true;
          sel.appendChild(opt);
        });
        updateStarterBanner(!!data.is_starter);
        if (data.current) {
          const filename = data.current.split("/").pop().split("\\").pop();
          const lbl = document.getElementById("template-filename");
          if (lbl) lbl.textContent = filename;
        }
      } catch (err) {
        console.error("Failed to fetch templates:", err);
      }
    }

    async function onTemplateFileSelect() {
      const sel = document.getElementById("sel-template-file");
      if (!sel || !sel.value) return;
      const newPath = sel.value;
      try {
        const res = await window.studioFetch("/api/template/switch", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ file: newPath, path: newPath })
        });
        if (res.ok) {
          const swData = await res.json();
          updateStarterBanner(!!swData.is_starter);
          const filename = newPath.split("/").pop().split("\\").pop();
          flashNotification(`Active file: ${filename}`, "var(--studio-green)");
          const lbl = document.getElementById("template-filename");
          if (lbl) lbl.textContent = filename;
          clearDraftDirty();
          await loadTemplateBlocks(0, true);
          await loadCompiledPreview();
        } else {
          const err = await res.text();
          alert("Failed to switch template: " + err);
        }
      } catch (err) {
        alert("Error switching template: " + err);
      }
    }

    function filterCatalogBlocks() {
      const inp = document.getElementById("catalog-search-inp");
      catalogSearchQuery = inp ? inp.value : "";
      renderCatalogDrawer();
    }

    function filterCatalogCategory(cat) {
      activeCatalogCategory = cat;
      document.querySelectorAll(".cat-tag-btn").forEach(btn => {
        btn.classList.toggle("active", btn.getAttribute("data-cat") === cat);
      });
      renderCatalogDrawer();
    }

    function onBlockDragStart(e, blockType) {
      draggedBlockType = blockType;
      e.dataTransfer.setData("text/plain", blockType);
      e.dataTransfer.effectAllowed = "copy";
      e.currentTarget.classList.add("dragging");
      document.querySelectorAll(".pk-insert-divider").forEach(d => {
        d.classList.add("drop-target-active");
      });
    }

    function onBlockDragEnd(e) {
      draggedBlockType = null;
      document.querySelectorAll(".catalog-card").forEach(c => c.classList.remove("dragging"));
      document.querySelectorAll(".pk-insert-divider").forEach(d => {
        d.classList.remove("drop-target-active", "drag-over");
      });
    }

    function onDividerDragOver(e) {
      e.preventDefault();
      e.dataTransfer.dropEffect = "copy";
      e.currentTarget.classList.add("drag-over");
    }

    function onDividerDragLeave(e) {
      e.currentTarget.classList.remove("drag-over");
    }

    async function onDividerDrop(e, afterId) {
      e.preventDefault();
      e.currentTarget.classList.remove("drag-over");
      const blockType = e.dataTransfer.getData("text/plain") || draggedBlockType;
      if (!blockType) return;
      await insertBlockFromCatalog(blockType, afterId);
    }

    async function insertBlockFromCatalog(blockType, afterId = -1, event = null) {
      if (event) event.stopPropagation();
      const item = COMPONENT_CATALOG.find(b => b.id === blockType);
      if (!item) return;

      const p = getActiveThemeParams();
      const curStyle = p.style;
      const curTheme = p.theme;

      let directive = item.snippet;
      if (!directive.includes('style="')) {
        directive = item.snippet.replace(`<!-- readme-kit:${item.id}`, `<!-- readme-kit:${item.id} style="${curStyle}" theme="${curTheme}"`);
      }

      try {
        const resp = await window.studioFetch("/api/template/insert_block", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            after_id: afterId,
            directive_raw: directive
          })
        });
        if (resp.ok) {
          flashNotification(`Added ${item.name}`, "var(--studio-green)");
          markDraftDirty();
          await loadTemplateBlocks();
          await loadCompiledPreview();
        } else {
          const err = await resp.text();
          alert("Failed to insert block: " + err);
        }
      } catch (e) {
        alert("Error inserting block: " + e);
      }
    }

    function downloadCurrentBlockSvg() {
      if (!lastRenderedSvgText) {
        alert("No rendered SVG available yet.");
        return;
      }
      const btype = document.getElementById("sel-type") ? document.getElementById("sel-type").value : "block";
      const blob = new Blob([lastRenderedSvgText], { type: "image/svg+xml;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `readmekit-${btype}.svg`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      flashNotification(`[OK] DOWNLOADED readmekit-${btype}.svg`, "var(--studio-cyan)");
    }

    async function exportCompiledMarkdown() {
      try {
        const resp = await window.studioFetch("/api/export/md");
        if (!resp.ok) {
          alert("Export MD failed: " + await resp.text());
          return;
        }
        const mdText = await resp.text();
        const blob = new Blob([mdText], { type: "text/markdown;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "README.md";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        flashNotification("[OK] DOWNLOADED README.md", "var(--studio-green)");
      } catch (e) {
        alert("Export MD error: " + e);
      }
    }

    async function exportProjectZip() {
      try {
        flashNotification("PACKAGING README.md + SVGs...", "var(--studio-amber)");
        const resp = await window.studioFetch("/api/export/zip");
        if (!resp.ok) {
          alert("Export ZIP failed: " + await resp.text());
          return;
        }
        const blob = await resp.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "readmekit-bundle.zip";
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        flashNotification("[OK] DOWNLOADED readmekit-bundle.zip", "var(--studio-green)");
      } catch (e) {
        alert("Export ZIP error: " + e);
      }
    }

    function markDraftDirty() {
      draftIsDirty = true;
      const badge = document.getElementById("draft-dirty-badge");
      const revBtn = document.getElementById("btn-revert-file");
      if (badge) badge.style.display = "inline-flex";
      if (revBtn) revBtn.style.display = "inline-flex";
    }

    function clearDraftDirty() {
      draftIsDirty = false;
      const badge = document.getElementById("draft-dirty-badge");
      const revBtn = document.getElementById("btn-revert-file");
      if (badge) badge.style.display = "none";
      if (revBtn) revBtn.style.display = "none";
    }

    async function saveTemplateToFile() {
      try {
        const resp = await window.studioFetch("/api/recompile", { method: "POST" });
        if (resp.ok) {
          flashNotification("[OK] TEMPLATE & README SAVED", "var(--studio-green)");
          clearDraftDirty();
          await loadTemplateBlocks(currentEditingBlockId, true);
          await loadCompiledPreview();
        } else {
          alert("Recompile failed");
        }
      } catch (e) {
        alert("Save failed: " + e);
      }
    }

    async function revertDraftChanges() {
      if (initialTemplateSnapshot === null) {
        clearDraftDirty();
        await loadTemplateBlocks();
        await loadCompiledPreview();
        return;
      }
      if (!confirm("Revert changes made in this session back to the last saved snapshot?")) return;
      try {
        const resp = await window.studioFetch("/api/template/restore", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ content: initialTemplateSnapshot })
        });
        if (resp.ok) {
          clearDraftDirty();
          await loadTemplateBlocks(0, true);
          await loadCompiledPreview();
          flashNotification("[OK] REVERTED TO LAST SAVED SNAPSHOT", "var(--studio-amber)");
        } else {
          alert("Revert failed: " + await resp.text());
        }
      } catch (e) {
        alert("Revert error: " + e);
      }
    }

    // Global Keyboard Shortcuts
    document.addEventListener("keydown", function(e) {
      if ((e.ctrlKey || e.metaKey) && e.key === "s") {
        e.preventDefault();
        if (currentStudioMode === "text") {
          applyFullTextEditorChanges(false);
        } else if (editorMode === "edit") {
          saveExistingBlockChanges();
        } else {
          executeInsertBlock();
        }
      }
    });

    function applyUrlDeepLink() {
      try {
        const sp = new URLSearchParams(window.location.search);
        const dlStyle = sp.get("style");
        const dlTheme = sp.get("theme");
        const dlMode = sp.get("mode");
        const dlBlock = sp.get("block");
        if (dlMode === "light" || dlMode === "dark") {
          switchPreviewTheme(dlMode);
        }
        if (dlStyle && ["pixel", "modern", "sketch"].includes(dlStyle)) {
          selectTopNavStyle(dlStyle);
        }
        if (dlTheme) {
          const topTheme = document.getElementById("top-nav-theme-select");
          if (topTheme && Array.from(topTheme.options).some(o => o.value === dlTheme)) {
            topTheme.value = dlTheme;
            onTopNavThemeChange();
          }
        }
        if (dlBlock) {
          const selType = document.getElementById("sel-type");
          const mappedBlock = dlBlock.startsWith("callout_") ? "callout" : (dlBlock === "header_compact" ? "header" : dlBlock);
          if (selType && Array.from(selType.options).some(o => o.value === mappedBlock)) {
            openInspector();
            switchEditorMode("insert");
            selType.value = mappedBlock;
            onTypeChange(false);
            if (dlBlock === "header_compact") {
              const chk = document.getElementById("chk-compact");
              if (chk) chk.checked = true;
            }
            if (dlBlock.startsWith("callout_")) {
              const selC = document.getElementById("sel-callout-type");
              if (selC) selC.value = dlBlock.replace("callout_", "");
            }
            updateContextualVisibility();
            renderCurrentBlock();
          }
        }
      } catch (_) {}
    }

    function configureTransportUI() {
      const t = window.STUDIO_TRANSPORT;
      if (!t) return;
      if (!t.supportsGitPush) {
        const btnGit = document.getElementById("btn-git-push");
        if (btnGit) btnGit.style.display = "none";
      }
      if (t.mode === "pyodide") {
        const btnZip = document.getElementById("btn-export-zip");
        const btnMd = document.getElementById("btn-export-md");
        const btnSave = document.getElementById("btn-save-file");
        if (btnZip) btnZip.style.display = "inline-flex";
        if (btnMd) btnMd.style.display = "inline-flex";
        if (btnSave) {
          btnSave.innerText = "Save Draft";
          btnSave.title = "Save current template draft to browser localStorage";
        }
      }
    }

    window.addEventListener("DOMContentLoaded", async () => {
      configureTransportUI();
      try {
        const savedStudioUiStyle = localStorage.getItem("prk_studio_ui_style") || "modern";
        applyStudioUiStyle(savedStudioUiStyle);
        const savedStudioUiAccent = localStorage.getItem("prk_studio_ui_accent") || "";
        applyStudioUiAccent(savedStudioUiAccent);
        const savedMode = localStorage.getItem("pk_studio_mode");
        if (savedMode === "view" || savedMode === "text") {
          setStudioMode(savedMode);
        }
        const savedTheme = localStorage.getItem("pk_preview_theme") || "dark";
        switchPreviewTheme(savedTheme);
        const savedStudioTheme = localStorage.getItem("prk_studio_theme") || "dark";
        setStudioTheme(savedStudioTheme);
      } catch (_) {
        applyStudioUiStyle("modern");
      }
      selectTopNavStyle("modern");
      onBlockStyleChange();
      if (window.STUDIO_TRANSPORT && window.STUDIO_TRANSPORT.readyPromise) {
        try { await window.STUDIO_TRANSPORT.readyPromise; } catch (_) {}
      }
      renderCatalogDrawer();
      await fetchTemplatesList();
      await loadTemplateBlocks(null, true);
      await loadCompiledPreview();
      updateCatalogPreviews(true);
      attachPreviewClickInterceptor();
      initSSE();
      applyUrlDeepLink();
    });
