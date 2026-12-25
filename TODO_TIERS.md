# READMEKIT — БЭКЛОГ БЛОКОВ TIER 2 И TIER 3

> **Статус Tier 1**: ✅ **ЗАВЕРШЕНО** (коммит `ef00024`) — `filetree`, `features` (`bento`), `flow` (`pipeline` & `layers`), `benchmark`, `comparison`, `repocard` реализованы во всех 3 стилях (`pixel` — `cyberpunk`/`tactical`/`minimal`, `modern` — `modern-clean`, `sketch` — `rough-doodle`). Полный реестр: [DOCS_BLOCKS_REGISTRY.md](DOCS_BLOCKS_REGISTRY.md).
> **Статус Tier 2**: ✅ **ЗАВЕРШЕНО** — `langs`, `github-stats`, `heatmap`, `mockup` (`showcase`), `navbar`, `badges`, `steps` реализованы во всех 3 стилях (5 канонических темах) с поддержкой GitHub API, компилятора, CLI, MCP, HUD Studio, галереи и автотестов.

Этот файл фиксирует оставшиеся недостающие блоки из анализа **63 реальных GitHub README** (30 флагманских репо, 25 трендовых/AI/template репо, 8 профилей разработчиков).

---

## Tier 2 — Высокая ценность (6 блоков)

Закрывают главные потребности профилей разработчиков (`username/username`) и полируют UX репозиториев.

### 1. `langs` — Полоса распределения языков (Language Breakdown Bar)
- **Частота**: ~60–80% профилей разработчиков (один из самых популярных виджетов `github-readme-stats/top-langs`).
- **Назначение**: Цветная сегментированная полоса (как в шапке GitHub-репозитория) + компактная легенда с процентами. Замена нестабильного внешнего API.
- **Синтаксис**:
  ```html
  <!-- readme-kit:langs repo="owner/repo" auto_fetch="true" limit="6" title="LANGUAGES" -->
  <!-- или локальный скан / ручной ввод: -->
  <!-- readme-kit:langs items="Python:68.4,TypeScript:18.2,CSS:8.1,HTML:5.3" -->
  ```
- **Источники авто-данных**: GitHub API `/repos/{owner}/{repo}/languages` или локальный подсчёт расширений файлов в проекте.
- **3 стиля**:
  - `pixel`: сегментированный HUD-бар из дискретных блоков + моноширинная легенда.
  - `modern`: гладкая скруглённая полоса (`rx="5"`) + цветные точки и Sans-легенда.
  - `sketch`: полоса с разнонаправленной штриховкой (`hatch` / `crosshatch`) и рукописной легендой.
- **Чеклист**:
  - [x] Парсер ручных значений + локальный сканер расширений
  - [x] `fetch_repo_languages()` в `generator/github_api.py` (с офлайн-фолбэком)
  - [x] Рендереры `modern`, `pixel` (3 темы), `sketch`
  - [x] Интеграция в компилятор, CLI, MCP, Studio и тесты

---

### 2. `github-stats` / `heatmap` — Статистика аккаунта и тепловая карта активности
- **Частота**: ~60–80% профилей (`github-readme-stats`, `streak-stats`, `activity-graph`).
- **Назначение**: Статическая SVG-замена внешних Vercel-виджетов, которые часто упираются в rate limit и визуально конфликтуют с темой README.
- **Синтаксис**:
  ```html
  <!-- readme-kit:github-stats username="Kazinagg" auto_fetch="true" title="GITHUB STATS" -->
  <!-- readme-kit:heatmap username="Kazinagg" title="CONTRIBUTION HEATMAP" weeks="26" -->
  ```
- **Источники авто-данных**: GitHub REST/GraphQL API (при наличии `GITHUB_TOKEN`) с детерминированным офлайн-фолбэком для превью/тестов.
- **3 стиля**:
  - `pixel`: HUD-карточка + квадратная матрица ячеек с неоновым градиентом яркости.
  - `modern`: скруглённые карточки и ячейки `rx="3"` с плавной шкалой интенсивности.
  - `sketch`: hand-drawn сетка со штриховкой по уровням активности и дудл-подписями.
- **Чеклист**:
  - [x] Карточка `github-stats` (stars, commits, PRs, issues, repos, rank/streak)
  - [x] Компонент `heatmap` (сетка недель × 7 дней + легенда Less→More)
  - [x] Интеграция в GitHub Action для автообновления по cron
  - [x] Рендереры `modern`, `pixel` (3 темы), `sketch` + тесты

---

### 3. `mockup` / `showcase` — Рамка для скриншотов и демо (Browser / Terminal / Before-After)
- **Частота**: **70–84%** репозиториев используют скриншоты, GIF или демо интерфейса.
- **Назначение**: Аккуратная декоративная обёртка вокруг реального скриншота/GIF (адресная строка браузера, окно терминала или полароид со скотчем) и вариант `Before / After` для CLI/линтеров/UI-инструментов.
- **Синтаксис**:
  ```html
  <!-- readme-kit:mockup type="browser" url="https://app.example.com" image="docs/demo.png" caption="Live Studio" -->
  <!-- readme-kit:mockup type="before-after" before="old.png" after="new.png" -->
  ```
- **Важно по GitHub**: внешние картинки не встраиваются в `<svg>` из-за ограничений Camo — использовать SVG-шапку/поддон вокруг HTML-таблицы (как `window`) либо `data:` URI для локальных превью/экспорта.
- **3 стиля**:
  - `pixel`: киберпанк/тактикал рамка монитора с адресной строкой `CRT // URL`.
  - `modern`: macOS traffic lights + pill-строка адреса + мягкий бордер.
  - `sketch`: Polaroid-рамка с кусочками washi tape по углам и подписью от руки.
- **Чеклист**:
  - [x] Режим `browser` (верхняя крышка + нижний поддон под Markdown `<img>`)
  - [x] Режим `before-after` (2-колоночный HTML/SVG-обёртка с ярлыками)
  - [x] Рендереры `modern`, `pixel` (3 темы), `sketch` + тесты

---

### 4. `navbar` — Панель навигации и переключатель языков (Quick Links & i18n Bar)
- **Частота**: **24–28%** крупных README (`supabase`, `dify`, `lobe-chat`, `open-webui`, `immich`).
- **Назначение**: Компактная строка ссылок-якорей (`Docs · Demo · Install · FAQ`) или языкового переключателя (`EN · RU · 中文 · 日本語`) без ручной вёрстки HTML-таблиц.
- **Синтаксис**:
  ```html
  <!-- readme-kit:navbar items="Overview:#overview,Install:#install,Docs:https://example.com,FAQ:#faq" -->
  <!-- readme-kit:navbar type="i18n" items="EN*:README.md,RU:README.ru.md,中文:README.zh.md" -->
  ```
- **Важно по GitHub**: для кликабельности каждого пункта компилятор должен эмитить отдельный компактный SVG внутри `<a href>` на каждую кнопку с единым выравниванием и разделителями.
- **3 стиля**:
  - `pixel`: моноширинные сегменты `[ ITEM ]` с неоновым разделителем `//`.
  - `modern`: чистые pill-ссылки с активным выделением текущего языка (`*`).
  - `sketch`: рукописные теги, обведённые маркером.
- **Чеклист**:
  - [x] Одиночные кликабельные сегменты в компиляторе
  - [x] Режим `i18n` с выделением активного языка (`*`)
  - [x] Рендереры `modern`, `pixel` (3 темы), `sketch` + тесты

---

### 5. `badges` — Групповая лента бейджей (Auto Badge Strip)
- **Частота**: **70%** репозиториев (`uv`, `fastapi`, `immich`, `bat`, `open-webui`).
- **Назначение**: Заменяет 4–6 ручных директив `<!-- readme-kit:chip ... -->` с `&nbsp;&nbsp;` одной короткой строкой и ровным выравниванием.
- **Синтаксис**:
  ```html
  <!-- readme-kit:badges repo="Kazinagg/readme-kit" items="stars,forks,version,license,issues" clickable="true" -->
  ```
- **3 стиля**: использует стилизацию существующего `chip` + общий расчёт отступов, выравнивания и авто-ссылок (`/stargazers`, `/issues`, `/releases`, `/network/members`).
- **Чеклист**:
  - [x] Парсер `items` + кастомные пары `label:value:url`
  - [x] Авто-подгрузка через `fetch_repo_data()` с офлайн-фолбэком
  - [x] Режим `clickable="true"` (набор `<a><img></a>` в одной строке)
  - [x] Тесты компилятора и всех 5 тем

---

### 6. `steps` — Пошаговый Quick Start (Numbered Stepper)
- **Частота**: **60%** репозиториев (`dify`, `lobe-chat`, `bun`, `ollama`, `plane`).
- **Назначение**: Визуальная полоса/стек нумерованных шагов `01 Install → 02 Configure → 03 Run` с короткими командами или описаниями.
- **Синтаксис**:
  ```html
  <!-- readme-kit:steps layout="horizontal" title="QUICK START" -->
  - num="01" title="Install" cmd="pip install readme-kit"
  - num="02" title="Init" cmd="readme-kit init --type modern"
  - num="03" title="Compile" cmd="readme-kit compile README.template.md"
  <!-- /readme-kit:steps -->
  ```
- **3 стиля**:
  - `pixel`: нумерованные HUD-модули `[01]`, `[02]`, `[03]` с PCB-соединителями.
  - `modern`: круглые бейджи номеров + скруглённые карточки и команды в `.font-mono`.
  - `sketch`: обведённые от руки цифры, стрелки и записки с командами.
- **Чеклист**:
  - [x] Горизонтальный (до 4 шагов) и вертикальный режимы
  - [x] Рендереры `modern`, `pixel` (3 темы), `sketch`
  - [x] Интеграция в компилятор, CLI, MCP, Studio и тесты

---

## Tier 3 — Специализированные блоки (4 блока)

Нишевые блоки для OSS-сообщества, бэкенд/CLI-документации и будущего стиля **Corporate & Academic (v7.x)**.

### 7. `contributors` & `sponsors` — Плашка контрибьюторов и спонсоров
- **Частота**: **26–32%** open-source репозиториев (`dify`, `lobe-chat`, `immich`, `cal.com`, `fastapi`, `tauri`).
- **Назначение**: Единостилевая альтернатива `contrib.rocks` и блоки спонсоров/бэкеров с тирами (`Gold`, `Silver`, `Supporters`).
- **Синтаксис**:
  ```html
  <!-- readme-kit:contributors repo="owner/repo" limit="18" auto_fetch="true" -->
  <!-- readme-kit:sponsors title="SPONSORS" -->
  - name="Acme Corp" tier="GOLD" url="https://acme.example"
  <!-- /readme-kit:sponsors -->
  ```
- **Примечание**: GitHub Camo не загружает внешние URL внутри SVG — при `auto_fetch` аватарки нужно кэшировать как встраиваемые data-URI (с лимитом размера) либо рендерить стилизованные монограммы/никнеймы.
- **Чеклист**:
  - [ ] Офлайн/онлайн загрузка списка контрибьюторов (монограммы + опц. data-URI)
  - [ ] Карточка тиров спонсоров (`GOLD` / `SILVER` / `BACKER`)
  - [ ] 3 стиля + тесты

---

### 8. `api` / `shortcuts` — REST/MCP-эндпоинты и клавиши (Hotkeys)
- **Частота**: частый паттерн в **60–92%** документации бэкенд-, CLI- и desktop-инструментов (`ollama`, `fastapi`, `lazygit`, `zed`).
- **Назначение**:
  - `api`: список эндпоинтов с цветными бейджами методов (`GET`, `POST`, `PUT`, `DELETE`, `MCP`).
  - `shortcuts`: визуальные клавиши-кейкапы (`Ctrl` + `Shift` + `P`) с описанием действия.
- **Синтаксис**:
  ```html
  <!-- readme-kit:api title="REST API" -->
  - method="GET" path="/api/themes" desc="List registered themes"
  - method="POST" path="/api/render" desc="Render SVG preview"
  <!-- /readme-kit:api -->

  <!-- readme-kit:shortcuts title="KEYBINDINGS" -->
  - keys="Ctrl+K" action="Open block catalog"
  - keys="Ctrl+S" action="Save and recompile"
  <!-- /readme-kit:shortcuts -->
  ```
- **Чеклист**:
  - [ ] Цветная карта HTTP/MCP-методов с учётом dark/light
  - [ ] Кейкап-рендер комбинаций клавиш (`+` разделитель)
  - [ ] 3 стиля + тесты

---

### 9. `deploy` / `actionbar` — Крупные CTA-кнопки (Deploy / Launch / Community)
- **Частота**: **20%** приложений и AI-проектов (`lobe-chat`, `cal.com`, `appwrite`, `Flowise`), + **68–73%** имеют ссылки на сообщество (`Discord`, `Docs`, `X`).
- **Назначение**: Выразительные карточки/кнопки (`Deploy to Vercel`, `Docker Compose`, `Open in Colab`, `Codespaces`, `Join Discord`), солиднее обычных мелких чипов.
- **Синтаксис**:
  ```html
  <!-- readme-kit:deploy items="docker:Docker,vercel:Vercel,colab:Colab,discord:Discord" clickable="true" -->
  ```
- **Чеклист**:
  - [ ] Встроенные 20×20 SVG-иконки платформ (Docker, Vercel, Railway, Colab, Codespaces, Discord, Telegram)
  - [ ] Кликабельный вывод `<a><img></a>` в компиляторе
  - [ ] 3 стиля + тесты

---

### 10. `paper` / `citation` — Карточка публикации (arXiv / Paper / Weights / BibTeX)
- **Частота**: **13%** общей выборки, но **почти 100%** ML/AI/Research-репозиториев (`transformers`, `DeepSeek-R1`, `vllm`, `browser-use`).
- **Назначение**: Строгая карточка научной работы: название, авторы, конференция/год, бейджи `arXiv` / `PDF` / `Weights` / `Dataset` и аккуратный блок цитирования. Отлично сочетается с запланированным стилем **Corporate & Academic (v7.x)**.
- **Синтаксис**:
  ```html
  <!-- readme-kit:paper title="Paper Title" authors="A. Author, B. Author" venue="NeurIPS 2026" arxiv="2601.12345" -->
  ```
- **Чеклист**:
  - [ ] Карточка `paper` (авторы, venue, идентификатор, статусные бейджи)
  - [ ] Опциональный блок BibTeX под раскрывающимся `<details>`
  - [ ] 3 стиля (+ задел под `corporate`/`academic`) + тесты

---

## Сопутствующие улучшения UX
- [ ] Отдельные формы-инспекторы для 6 блоков Tier 1 в HUD Studio (`index.html` + `app.js`)
- [ ] Стиль 4: **Corporate & Academic** (см. Эпик 4 в [TODO.md](TODO.md))
- [ ] Рекомендуемый порядок следующей волны: `badges` → `navbar` → `langs` → `steps` → `github-stats`/`heatmap` → `mockup`
