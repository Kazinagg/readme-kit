---
name: pixel-readme
description: "Use this skill whenever the user asks to create, format, style, or upgrade a GitHub README, profile README, or repository documentation with ReadmeKit v7.2.0 (formerly Pixel Readme Kit). Covers 3 Visual Styles (Modern Clean Vector, Pixel Retro-Tech, Hand-Drawn Sketch), 5 canonical themes & 13+ presets, all 29 SVG block types (including Tier-1 & Tier-2: filetree, features, flow, benchmark, comparison, repocard, langs, github-stats, heatmap, mockup, navbar, badges, steps), Markdown compiler directives (<!-- readme-kit:... -->), multi-mode theming (auto, dark, light, transparent, gh, picture), Camo-proxy cache busting, live Studio (local + Online Pyodide WASM), GitHub Action (Kazinagg/readme-kit@v7), and native stdio MCP server. Canonical specification is in DESIGN_SYSTEM.md and DOCS_BLOCKS_REGISTRY.md."
---

# ReadmeKit v7.2.0 — Universal Multi-Style Design System, 29-Block Compiler & MCP Server

Этот навык используется AI-агентом для проектирования, стилизации и автоматической сборки GitHub README и профилей в рамках универсальной системы кастомизации **ReadmeKit v7.2.0** (ранее Pixel Readme Kit).

> [!IMPORTANT]
> **Единый источник правды по геометрии, палитрам и блокам**:
> - [DESIGN_SYSTEM.md](file:///d:/ForWorkStudy/Projects/Readmekit/DESIGN_SYSTEM.md) — спецификация стилей и тем.
> - [DOCS_BLOCKS_REGISTRY.md](file:///d:/ForWorkStudy/Projects/Readmekit/DOCS_BLOCKS_REGISTRY.md) — полный реестр всех 29 типов блоков.

---

## Фундаментальные принципы архитектуры

1. **Трёхуровневая ортогональность (Style → Theme → Preset)**:
   - **Стиль (`style`)**: `pixel` (Retro-Tech / 8-Bit), `modern` (Clean Vector / SaaS), `sketch` (Hand-Drawn / Excalidraw).
   - **Тема (`theme`, 5 канонических)**: `cyberpunk`, `tactical`, `minimal` (стиль `pixel`); `modern-clean` (стиль `modern`); `rough-doodle` (стиль `sketch`).
   - **Расцветка (`preset`, 13+ палитр)**: независима от формы (`cyberpunk`, `neon-matrix`, `synthwave`, `amber`, `tactical`, `tokyo`, `clean-mono`, `slate-dark`, `nordic-frost`, `linear-violet`, `emerald-clean`, `excali-dark`, `whiteboard`, `notebook-graph`, `blueprint-sketch`).
2. **Адаптивная мульти-режимность (`mode`)**:
   - `mode="auto"` (**по умолчанию**): единый автономный SVG с нативными CSS-переменными и `@media (prefers-color-scheme: dark)`.
   - `mode="dark"` | `mode="light"` | `mode="transparent"`.
   - `mode="gh"`: пара файлов `-dark.svg` / `-light.svg` с `#gh-dark-mode-only` / `#gh-light-mode-only`.
   - `mode="picture"`: HTML5 `<picture>` с `(prefers-color-scheme: dark/light)`.
3. **Anti-Collision Engine & Mobile Readability**: автоматический даунскейлинг и перенос заголовков, динамическая высота шапок/алертов, шрифты `>= 11px`.
4. **100% Живой Markdown-текст**: текст внутри окон, цитат, мокапов и терминалов остаётся копируемым Markdown.
5. **Чистый stdlib runtime**: 0 внешних зависимостей, 240+ автотестов, иммунитет к GitHub Camo через `--bust-cache` (`?v=<hash>`).

---

## 3 Глобальных стиля

| Характеристика | Pixel (`pixel`) | Modern (`modern`) | Sketch (`sketch`) |
| :--- | :--- | :--- | :--- |
| **Геометрия** | Скосы 45°, 90° ступени, зацепы | Скругления `rx="8..16"`, pill-бейджи | Jitter-штрихи, двойные контуры, washi-скотч |
| **Заливка** | Дизеринг 4×4 / 2×2 | Мягкие градиенты и Area Fill | Карандашная штриховка (`hatch` / `crosshatch`) |
| **Типографика** | Псевдо-3D растровый + Mono | Sans-Serif (`Inter`) + Mono | Рукописный (`Virgil` / `Chalkboard`) |
| **Канонические темы** | `cyberpunk`, `tactical`, `minimal` (`tokyo`) | `modern-clean` (`slate-dark`, `nordic-frost`, `linear-violet`, `emerald-clean`) | `rough-doodle` (`excali-dark`, `whiteboard`, `notebook-graph`, `blueprint-sketch`) |

---

## Полный список 29 типов блоков

Поддерживаются директивы `<!-- readme-kit:<block> ... -->` (а также устаревший алиас `<!-- pixel-kit:<block> ... -->` для обратной совместимости):

- **Core (16)**: `header` (вкл. `compact="true"`), `window`, `terminal`, `quote`, `callout`, `footer`, `divider`, `splitter`, `chip`, `metrics`, `progress`, `techstack`, `timeline`, `starchart`, `profile`, `social`.
- **Tier 1 (6)**: `filetree`, `features` (`bento`), `flow` (`architecture`), `benchmark`, `comparison`, `repocard`.
- **Tier 2 (7)**: `langs`, `github-stats`, `heatmap`, `mockup` (`showcase`), `navbar`, `badges`, `steps`.

---

## Способ 1: Компилятор Markdown (рекомендуемый воркфлоу)

```bash
# Установка (из GitHub, без PyPI)
pip install git+https://github.com/Kazinagg/readme-kit.git

# Компиляция шаблона README.template.md -> README.md
readme-kit compile --input README.template.md --output README.md --assets-dir assets/generated --fetch-github --clean-assets --bust-cache

# Или запуск из локального клона
python -m generator.cli compile --input README.template.md --output README.md --assets-dir assets/generated --bust-cache --fetch-github

# Полная синхронизация (fetch-github + bust-cache + clean-assets)
readme-kit sync --input README.template.md --output README.md --assets-dir assets/generated
```

### Примеры ключевых директив

#### Core-блоки
```markdown
<!-- readme-kit:header style="modern" theme="slate-dark" title="PROJECT NAME" subtitle="SYSTEM SPECIFICATION" tag="v7.2.0" spec1="RUNTIME: PYTHON 3.10+" spec2="BLOCKS: 29 TYPES" spec3="DEPS: ZERO" mode="auto" out="assets/header.svg" -->
<!-- readme-kit:profile style="modern" theme="slate-dark" name="ALEX DEV" role="SYSTEMS ARCHITECT" bio="Building deterministic tools." status="AVAILABLE" location="UTC+3" badge="LVL_99" out="assets/profile.svg" -->
<!-- readme-kit:starchart style="sketch" theme="excali-dark" repo="owner/repo" auto_fetch="true" title="STAR GROWTH TRAJECTORY" out="assets/starchart.svg" -->
<!-- readme-kit:social style="pixel" theme="cyberpunk" title="MY PROJECT" subtitle="CORE FRAMEWORK" repo="owner/repo" tags="PYTHON,SVG,HUD" out="assets/social.svg" -->
<!-- readme-kit:metrics style="modern" theme="slate-dark" out="assets/metrics.svg" -->
- label="BLOCKS" value="29" delta="Tier 1+2" trend="up"
- label="RENDER" value="38ms" delta="Stdlib" trend="neutral"
<!-- /readme-kit:metrics -->
<!-- readme-kit:progress style="pixel" theme="cyberpunk" value="100" label="RELEASE v7.2" sub="All 29 blocks ready" out="assets/progress.svg" -->
<!-- readme-kit:techstack style="modern" theme="slate-dark" items="python,rust,docker,git,fastapi" columns="5" out="assets/techstack.svg" -->
<!-- readme-kit:timeline style="pixel" theme="cyberpunk" out="assets/timeline.svg" -->
- title="v5.0 ORTHOGONAL" date="2026-Q1" status="COMPLETED" desc="Style / Theme / Preset layers"
- title="v7.2 TIER 1 & 2" date="2026-Q4" status="ACTIVE" desc="29 blocks + WASM Studio"
<!-- /readme-kit:timeline -->
<!-- readme-kit:window style="modern" theme="modern-clean" title="ARCHITECTURE" tag="[OPEN]" out_top="assets/win-top.svg" out_bottom="assets/win-bottom.svg" -->
Живой Markdown-контент внутри окна.
<!-- /readme-kit:window -->
<!-- readme-kit:terminal style="pixel" theme="cyberpunk" title="CLI.SYS" state="closed" -->
```bash
readme-kit studio --open
```
<!-- /readme-kit:terminal -->
<!-- readme-kit:quote style="sketch" theme="rough-doodle" badge="NOTE" title="SPEC NOTICE" subtitle="Flows into live blockquote" -->
Текст цитаты в живом Markdown.
<!-- /readme-kit:quote -->
<!-- readme-kit:callout style="pixel" theme="cyberpunk" type="warning" title="WARNING" subtitle="Important operational note" -->
<!-- readme-kit:divider style="modern" theme="modern-clean" -->
<!-- readme-kit:splitter style="pixel" theme="tactical" label="[MODULE: AUTH]" -->
<!-- readme-kit:chip style="modern" theme="slate-dark" text="v7.2.0" href="#top" -->
<!-- readme-kit:footer style="modern" theme="modern-clean" status="SESSION NOMINAL" nav="RETURN TO TOP" sub="READMEKIT v7.2.0" -->
```

#### Tier-1 блоки (v7.0)
```markdown
<!-- readme-kit:filetree style="modern" theme="modern-clean" title="PROJECT STRUCTURE" out="assets/filetree.svg" -->
my-repo/
├── generator/      # Core SVG engine
├── tests/          # Automated tests
└── README.md
<!-- /readme-kit:filetree -->

<!-- readme-kit:features style="modern" theme="modern-clean" columns="3" title="WHY READMEKIT" subtitle="BENTO GRID" out="assets/features.svg" -->
- icon="zap" title="Incremental Builds" desc="SHA-256 cache skips unchanged SVGs." badge="FAST"
- icon="shield" title="Zero Dependencies" desc="Pure Python stdlib runtime." highlight="true"
<!-- /readme-kit:features -->

<!-- readme-kit:flow style="pixel" theme="cyberpunk" layout="pipeline" title="BUILD PIPELINE" out="assets/flow.svg" -->
<!-- readme-kit:benchmark style="modern" theme="modern-clean" title="BUILD TIME" unit="s" lower_is_better="true" out="assets/benchmark.svg" -->
- label="ReadmeKit" value="0.04" highlight="true"
- label="Headless Render" value="2.10"
<!-- /readme-kit:benchmark -->
<!-- readme-kit:comparison style="sketch" theme="rough-doodle" title="HOW WE COMPARE" out="assets/comparison.svg" -->
<!-- readme-kit:repocard style="modern" theme="modern-clean" columns="2" out="assets/repocard.svg" -->
```

#### Tier-2 блоки (v7.2)
```markdown
<!-- readme-kit:langs style="modern" theme="modern-clean" items="Python:64.2,TypeScript:21.5,CSS:8.8,HTML:5.5" title="LANGUAGES" out="assets/langs.svg" -->
<!-- readme-kit:github-stats style="pixel" theme="cyberpunk" username="Kazinagg" auto_fetch="true" title="GITHUB STATS" out="assets/github-stats.svg" -->
<!-- readme-kit:heatmap style="modern" theme="emerald-clean" username="Kazinagg" weeks="26" title="CONTRIBUTION HEATMAP" out="assets/heatmap.svg" -->
<!-- readme-kit:mockup style="modern" theme="modern-clean" type="browser" url="https://kazinagg.github.io/readme-kit/" image="docs/demo.png" caption="Live Studio" -->
<!-- readme-kit:navbar style="modern" theme="modern-clean" items="Overview*:#overview,Install:#install,Docs:https://kazinagg.github.io/readme-kit/" -->
<!-- readme-kit:badges style="pixel" theme="cyberpunk" repo="Kazinagg/readme-kit" items="stars,forks,version,license" clickable="true" -->
<!-- readme-kit:steps style="sketch" theme="rough-doodle" layout="horizontal" title="QUICK START" out="assets/steps.svg" -->
- num="01" title="Install" cmd="pip install git+https://github.com/Kazinagg/readme-kit.git"
- num="02" title="Init" cmd="readme-kit init --category repo --type modern"
- num="03" title="Compile" cmd="readme-kit compile --fetch-github --bust-cache"
<!-- /readme-kit:steps -->
```

---

## Способ 2: Интерактивная Студия (локальная и Online WASM)

- **Online Studio (GitHub Pages, без установки)**: https://kazinagg.github.io/readme-kit/studio/
- **Локальный запуск без клонирования**:
  ```bash
  pipx run --spec git+https://github.com/Kazinagg/readme-kit.git readme-kit studio --open
  ```
- **Из исходников**:
  ```bash
  python -m generator.cli studio --open --port 8080
  python -m generator.cli serve --template README.template.md --open
  ```

---

## Способ 3: GitHub Action (`Kazinagg/readme-kit@v7`)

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
      - uses: stefanzweifel/git-auto-commit-action@v5
        with:
          commit_message: "chore(readme): sync live github stars & telemetry [skip ci]"
```

---

## Способ 4: Нативный stdio MCP Сервер

```bash
python -m generator.mcp_server
```

Доступные инструменты (`TOOLS_METADATA` в `generator/mcp_server.py`):
1. `compile_readme` — компиляция шаблона Markdown в `README.md` с генерацией SVG, кэшем, `--clean-assets`, `--dry-run`, `--bust-cache`.
2. `render_block` — рендер любого из 29 блоков (`header`, `footer`, `callout`, `frame`, `chip`, `divider`, `splitter`, `metrics`, `progress`, `techstack`, `timeline`, `social`, `starchart`, `profile`, `filetree`, `features`/`bento`, `flow`/`architecture`, `benchmark`, `comparison`, `repocard`, `langs`, `github-stats`, `heatmap`, `mockup`/`showcase`, `navbar`, `badges`, `steps`).
3. `validate_template` — проверка синтаксиса директив, длины текста и рисков наложений.
4. `scaffold_project` — скаффолдинг нового `README.template.md`.
5. `inspect_safe_zones` — расчёт безопасных зон, даунскейлинга и переноса строк.

---

## Способ 5: Одиночные SVG через CLI и Scaffolder

```bash
readme-kit init --category repo --type modern --title "MY-LIB"
readme-kit init --category profile --type sketch --title "ALEX DEV"
readme-kit header --style modern --theme slate-dark --title "MY PROJECT" -o assets/header.svg
readme-kit langs --style modern --items "Python:70,TypeScript:30" -o assets/langs.svg
readme-kit steps --style sketch --layout horizontal -o assets/steps.svg
```

---

## Критические правила вёрстки

1. **Запрет `<img>` внутри `<summary>`** — используйте `<kbd>` / `<b>` / `<code>`.
2. **Таблицы на 100% ширины** — `<table width="100%"><tr><td width="2000">`.
3. **XML-валидация** — экранируйте `&`, `<`, `>` и проверяйте каждый SVG через `xml.etree.ElementTree.fromstring()`.
4. **Адаптивный поток и шрифты `>= 11px`** — учитывайте мобильную читаемость и избегайте микрошрифтов.
5. **GitHub Camo**: внешние картинки не встраиваются внутрь `<svg>`, для `mockup` и `window` используйте SVG-крышки вокруг HTML/Markdown разметки; добавляйте `--bust-cache` для сброса прокси-кэша.
