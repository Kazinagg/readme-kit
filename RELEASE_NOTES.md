# ReadmeKit v7.2.0 — Release Notes & Marketplace Package

> **Инструкция для публикации релиза**:
> 1. Ссылка: [https://github.com/Kazinagg/readme-kit/releases](https://github.com/Kazinagg/readme-kit/releases) (откройте Draft Release `v7.2.0` -> `Edit`).
> 2. Поставьте галочку `Publish this Action to the GitHub Marketplace`.
> 3. Убедитесь, что выбраны категории `Utilities` и `Continuous integration`, `Pre-release` **не** отмечен, `Set as the latest release` отмечен.
> 4. Нажмите `Publish release`.

---

## Параметры формы

- **Tag**: `v7.2.0` *(Target: `main`; плавающий мажорный тег `v7` также указывает на `v7.2.0`)*
- **Title**: `v7.2.0 — 29 Blocks (Tier 1 & 2), Multi-Style Engine & Online WASM Studio`
- **Pre-release**: **НЕ СТАВИТЬ** *(иначе GitHub заблокирует публикацию в Marketplace)*
- **Set as the latest release**: **ДА** (отмечено)
- **Primary Category**: `Utilities`
- **Additional Category**: `Continuous integration`

---

## Текст описания для Release Notes:

```markdown
# ReadmeKit v7.2.0

Universal SVG design system, 29-block Markdown compiler, live Web Studio (WASM), and automated GitHub Action for repositories and developer profiles.

## What's New Since v5.1.0

### Tier-1 Blocks (6 new blocks across Pixel, Modern & Sketch)
- `filetree` — annotated repository structure trees
- `features` (`bento`) — bento feature grids with icon badges & highlights
- `flow` (`architecture`) — pipeline and layered architecture diagrams
- `benchmark` — horizontal benchmark bar charts
- `comparison` — feature comparison matrices
- `repocard` — multi-column repository showcase cards

### Tier-2 Blocks (7 new blocks across Pixel, Modern & Sketch)
- `langs` — language breakdown bars (GitHub API, local scan, or manual)
- `github-stats` — account telemetry cards with offline fallbacks
- `heatmap` — multi-week contribution activity heatmaps
- `mockup` (`showcase`) — browser/terminal frames and before/after wrappers
- `navbar` — clickable anchor navigation & i18n language bars
- `badges` — grouped clickable GitHub stat strips
- `steps` — horizontal & vertical numbered quick-start steppers

### Modern Style & Compiler Fixes
- Direct table capping outside tables for clean Modern windows
- Color-matched seam top cap (`1.3c`) and slim repository footer (`F4`)
- Fixed SVG `<circle>` `y` → `cy` attribute bug across renderers
- Hardened `action.yml` to install directly from `${{ github.action_path }}` (no PyPI 404 latency)

### Online WASM Studio, Catalog & Studio UX
- Zero-backend Browser Studio powered by Pyodide WASM: https://kazinagg.github.io/readme-kit/studio/
- Full 34×5×2 (340 validated SVGs) interactive catalog on GitHub Pages: https://kazinagg.github.io/readme-kit/
- New `TEXT` mode in Studio, decoupled Studio Theme switcher, isolated light preview tables, Modern style default
- Stitched 3-theme README hero (Pixel · Modern · Sketch)
- Unified package/CLI/MCP/Studio version to `7.2.0`, added Tier-2 blocks to MCP `render_block` schema, synced self-contained Agent Skill bundle
- Pure Python standard library runtime, zero external dependencies, 240 unit tests passing

## GitHub Action Usage

Automated cron sync for repository stars, metrics, languages, heatmaps, and profile dossiers:

```yaml
name: Sync README Telemetry
on:
  schedule:
    - cron: '0 0 * * *'
  workflow_dispatch:

jobs:
  telemetry-sync:
    runs-on: ubuntu-latest
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4

      - name: Compile ReadmeKit
        uses: Kazinagg/readme-kit@v7
        with:
          fetch-github: 'true'
          bust-cache: 'true'
          clean-assets: 'true'
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}

      - name: Push Updated Assets
        uses: stefanzweifel/git-auto-commit-action@v5
        with:
          commit_message: "chore(readme): sync live github stars & telemetry [skip ci]"
```

## CLI & Zero-Install Studio

```bash
# Run Live Studio without cloning (via pipx from GitHub)
pipx run --spec git+https://github.com/Kazinagg/readme-kit.git readme-kit studio --open

# Or install via pip directly from GitHub
pip install git+https://github.com/Kazinagg/readme-kit.git
readme-kit studio --open

# Compile template
readme-kit compile --input README.template.md --output README.md --fetch-github --bust-cache --clean-assets
```

## Links

- Online Docs & Catalog: https://kazinagg.github.io/readme-kit/
- Online Studio (WASM): https://kazinagg.github.io/readme-kit/studio/
- Repository: https://github.com/Kazinagg/readme-kit
```
