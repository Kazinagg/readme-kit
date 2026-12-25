# Полный реестр компонентов ReadmeKit (29 типов блоков)

Документ содержит полный перечень всех 29 компонентов генератора, их директивы разметки, атрибуты и визуальные особенности во всех 5 канонических темах дизайн-системы.

---

## Архитектурная модель: 3 Уровня Дизайн-Системы

```
1. СТИЛЬ (Style / Visual Paradigm):
   • PIXEL   — Ретро-пиксели, 8-bit, Sci-Fi HUD
   • MODERN  — Чистый вектор, скругления, Silicon Valley / Linear
   • SKETCH  — Рукотворный скетч, Excalidraw, штриховка, скотч

2. ТЕМА (Theme / Geometric Flavor) — 5 канонических тем:
   • cyberpunk     (Стиль: pixel)  — 3D-шрифт, радар 360°, эквалайзер, неоновые акценты
   • tactical      (Стиль: pixel)  — Скосы 45°, chevron hazard stripes, прицел crosshair, лазер
   • minimal       (Стиль: pixel)  — Tokyo Minimal, швейцарская сетка, dot-matrix, чистые контуры
   • modern-clean  (Стиль: modern) — Скругленные карточки, градиенты, чистый вектор
   • rough-doodle  (Стиль: sketch) — Неровный карандашный контур, Excalidraw, штриховка

3. РАСЦВЕТКА (Color Preset / Palette):
   • Для cyberpunk:    cyberpunk, neon-matrix, matrix, synthwave, amber
   • Для tactical:     tactical, amber
   • Для minimal:      minimal, tokyo, clean-mono
   • Для modern-clean: slate-dark, nordic-frost, linear-violet, emerald-clean, modern-slate, clean-mono
   • Для rough-doodle: excali-dark, whiteboard, notebook-graph, blueprint-sketch
```

---

## Сводная таблица компонентов

| № | Тип блока (`block_type`) | Функция генератора | Категория | Поддержка тем (все 5) |
|---|--------------------------|-------------------|-----------|-----------------------|
| 1 | `header` | `generate_header` | Баннеры и заголовки | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 2 | `window` | `generate_frame` (top/bottom) | Контейнеры контента | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 3 | `terminal` | `generate_frame` (term_top/bottom)| Контейнеры консоли | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 4 | `quote` | `generate_callout` (is_quote=True)| Цитаты и заметки | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 5 | `callout` | `generate_callout` | Предупреждения и плашки| Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 6 | `footer` | `generate_footer` | Подвалы и навигация | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 7 | `divider` | `generate_divider` | Разделители линий | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 8 | `splitter` | `generate_splitter` | Разделители секций | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 9 | `chip` | `generate_chip` | Бейджи и микро-теги | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 10 | `metrics` | `generate_metrics` | KPI и карточки метрик | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 11 | `progress` | `generate_progress` | Индикаторы прогресса | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 12 | `techstack` | `generate_techstack` | Сетка технологий | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 13 | `timeline` | `generate_timeline` | Хронология и роадмап | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 14 | `starchart` | `generate_starchart` | График звезд GitHub | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 15 | `profile` | `generate_profile_card` | Карточка профиля автора| Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 16 | `social` | `generate_social` | OpenGraph / Соц-карточка | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 17 | `filetree` | `generate_filetree` | Дерево проекта | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 18 | `features` (`bento`) | `generate_features` | Сетка фич / Bento | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 19 | `flow` (`architecture`) | `generate_flow` | Схема / Пайплайн | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 20 | `benchmark` | `generate_benchmark` | Бар-чарт бенчмарков | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 21 | `comparison` | `generate_comparison` | Матрица сравнения | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 22 | `repocard` | `generate_repocard` | Карточки репозиториев | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 23 | `langs` | `generate_langs` | Распределение языков | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 24 | `github-stats` | `generate_github_stats` | Статистика аккаунта | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 25 | `heatmap` | `generate_heatmap` | Тепловая карта активности | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 26 | `mockup` (`showcase`) | `generate_mockup` | Рамка скриншотов / демо | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 27 | `navbar` | `generate_navbar` / `generate_navbar_item` | Панель навигации / i18n | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 28 | `badges` | `generate_badges` | Групповая лента бейджей | Cyberpunk / Tactical / Minimal / Modern / Sketch |
| 29 | `steps` | `generate_steps` | Пошаговый Quick Start | Cyberpunk / Tactical / Minimal / Modern / Sketch |

---

## Подробное описание каждого блока

### 1. `header` — Заголовочный баннер (Hero Header)
- **Назначение**: Главный баннер репозитория или страницы.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:header title="PROJECT TITLE" subtitle="System Descriptor" tag="[V4.2]" spec1="PYTHON 3.11+" spec2="100% SVG" spec3="NOMINAL" style="pixel" theme="cyberpunk" preset="cyberpunk" mode="auto" -->
  ```
- **Параметры**:
  - `title` (str, обяз.): Главный заголовок.
  - `subtitle` (str): Подзаголовок / описание.
  - `tag` (str): Угловой тег (по умолчанию `[SYS_INIT]`).
  - `spec1`, `spec2`, `spec3` (str): Три технических параметра в правой колонке.
  - `compact` (bool): Компактный режим высотой 100px вместо 160px.
  - `tag_url`, `close_url` (str): Ссылки кликабельности для тега и кнопки закрытия.
- **Особенности в темах**:
  - `cyberpunk`: 3D пиксельный экструдированный шрифт, круговой радар 360°, полоса аудио-эквалайзера.
  - `tactical`: Скосы 45°, прицельная сетка crosshair, лазерная линия сканирования, трафаретные элементы.
  - `minimal`: Чистая точечная сетка dot-matrix, швейцарская типографика, минималистичные контуры.
  - `modern-clean`: Скругленные векторные углы, мягкие тени и градиенты.
  - `rough-doodle`: Рукописный шрифт, неровный двойной контур, декоративный скотч в углах.

---

### 2. `window` — Карточный контейнер (Window Enclosure)
- **Назначение**: Оборачивает произвольный Markdown-контент в рамку окна.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:window title="CORE // ARCHITECTURE" tag="[SYS_LOG]" style="pixel" theme="tactical" -->
  Ваш markdown контент, таблицы, списки или текст.
  <!-- /pixel-kit:window -->
  ```
- **Параметры**:
  - `title` (str): Заголовок окна.
  - `tag` (str): Статусный тег окна.
  - `tag_url`, `close_url` (str): Интерактивные ссылки.
  - `out_top`, `out_bottom` (str): Пользовательские имена файлов верхней и нижней крышки.

---

### 3. `terminal` — Консольный контейнер (Terminal Shell)
- **Назначение**: Оборачивает терминальные логи, примеры запуска команд и код.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:terminal title="BASH // DEPLOYMENT" tag="[ONLINE]" style="pixel" theme="cyberpunk" -->
  ```bash
  $ python -m generator.server --port 3000
  [OK] SERVER ONLINE
  ```
  <!-- /pixel-kit:terminal -->
  ```
- **Параметры**:
  - `title` (str): Заголовок консоли.
  - `tag` (str): Статусный тег.
  - `state` (str): `open` или `closed`.

---

### 4. `quote` — Архитектурная цитата / Заметка (Specification Notice)
- **Назначение**: Выделение важных архитектурных заметок и цитат.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:quote title="ARCHITECTURAL NOTICE" subtitle="Component standard" badge="NOTE" style="modern" theme="modern-clean" -->
  Текст цитаты или разъяснения архитектуры.
  <!-- /pixel-kit:quote -->
  ```
- **Параметры**:
  - `title` (str): Заголовок плашки.
  - `subtitle` (str): Подпись / контекст.
  - `badge` (str): Тип бейджа (`NOTE`, `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`).
  - `badge_color` (str): Hex цвет бейджа.

---

### 5. `callout` — Автономная плашка уведомления (Alert Banner)
- **Назначение**: Однострочный информационный баннер для привлечения внимания.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:callout title="SECURITY ADVISORY" subtitle="Update dependency versions to latest patch" type="warning" style="pixel" theme="tactical" -->
  ```
- **Параметры**:
  - `title` (str): Заголовок уведомления.
  - `subtitle` (str): Поясняющий текст.
  - `type` (str, алиас `callout_type`): Тип (`note`, `tip`, `important`, `warning`, `caution`, `critical`, `success`).
  - `badge_color` (str): Пользовательский цвет бейджа.

---

### 6. `footer` — Подвал и статусная полоса (Footer Status Bar)
- **Назначение**: Закрывающий блок README с навигацией «Наверх» и системным статусом.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:footer status="SYSTEM NOMINAL // ALL TESTS GREEN" nav="BACK TO TOP [^]" sub="BUILD 5.2.0" style="pixel" theme="minimal" -->
  ```
- **Параметры**:
  - `status` (str): Статусный текст слева.
  - `nav` (str, алиас `nav_text`): Текст ссылки возврата наверх справа.
  - `sub` (str, алиас `sub_text`): Вторичная техническая информация.

---

### 7. `divider` — Декоративный разделитель (Horizontal Rule)
- **Назначение**: Разделение смысловых блоков страницы стилизованной линией.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:divider style="pixel" theme="cyberpunk" -->
  ```
- **Параметры**:
  - `width` (int): Ширина в пикселях (по умолчанию 850).
- **Особенности в темах**:
  - `cyberpunk`: Оптическая шина с неоновыми импульсами в центре.
  - `tactical`: Полосатый Mil-Spec паттерн со скосами 45°.
  - `minimal`: Сверхтонкая швейцарская линия с координатными засечками.
  - `modern-clean`: Мягкий градиентный переход.
  - `rough-doodle`: Живая карандашная волнистая линия.

---

### 8. `splitter` — Разделитель секций с заголовком (Section Splitter)
- **Назначение**: Разделитель с встроенным центрированным заголовком секции.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:splitter label="SECTION // CORE ARCHITECTURE" style="sketch" theme="rough-doodle" -->
  ```
- **Параметры**:
  - `label` (str): Текст названия секции.

---

### 9. `chip` — Компактный бейдж (Micro Status Chip)
- **Назначение**: Статусы, версии, ссылки на лицензию, счетчики звезд.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:chip text="STATUS: 200 OK" type="decay" decay_dir="right" style="pixel" theme="cyberpunk" -->
  ```
- **Параметры**:
  - `text` (str): Текст бейджа.
  - `type` (str): Вариант геометрии (`closed`, `decay`, `badge`).
  - `decay_dir` (str): Направление пиксельного рассеивания (`left`, `right`, `both`).

---

### 10. `metrics` — Панель показателей (KPI Metrics Grid)
- **Назначение**: Отображение 1–4 карточек ключевых метрик проекта.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:metrics items="CORE UPTIME: 99.98% | LATENCY: 12ms | MEMORY: 64MB" style="modern" theme="modern-clean" -->
  ```
  Или контейнерная форма:
  ```html
  <!-- pixel-kit:metrics style="pixel" theme="cyberpunk" -->
  card label="UPTIME" value="99.9%" delta="+0.2%" status="NOMINAL"
  card label="REQUESTS" value="1.4M" delta="+12%" status="PEAK"
  <!-- /pixel-kit:metrics -->
  ```

---

### 11. `progress` — Шкала выполнения (Progress Gauge)
- **Назначение**: Индикатор готовности проекта, покрытия тестами или использования ресурсов.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:progress value="85" label="SPRINT COMPLETION" sub="34 OF 40 TASKS COMPLETED" style="pixel" theme="tactical" -->
  ```
- **Параметры**:
  - `value` (int): Значение от 0 до 100.
  - `label` (str): Название метрики.
  - `sub` (str): Подпись / детализация.

---

### 12. `techstack` — Сетка технологий (Tech Stack Matrix)
- **Назначение**: Презентация стека технологий с векторными пиктограммами.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:techstack items="python,rust,docker,git,typescript" columns="5" style="sketch" theme="rough-doodle" -->
  ```
- **Параметры**:
  - `items` (str или список): Идентификаторы технологий (`python`, `cpp`, `rust`, `docker`, `git`, `javascript`, `typescript`, `react`, `html`, `css` и т.д.).
  - `columns` (int): Количество колонок (от 2 до 8).

---

### 13. `timeline` — Дорожная карта (Roadmap / Timeline)
- **Назначение**: Хронология релизов, этапов разработки или вех проекта.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:timeline style="pixel" theme="cyberpunk" -->
  milestone title="v1.0 GENESIS" date="2024-Q1" status="COMPLETED" desc="Core pixel engine and 8-bit typography"
  milestone title="v2.0 VECTOR" date="2025-Q2" status="ACTIVE" desc="Modern clean vector paradigms"
  milestone title="v3.0 HORIZON" date="2026-Q4" status="PLANNED" desc="Universal 3-tier design system kit"
  <!-- /pixel-kit:timeline -->
  ```

---

### 14. `starchart` — График динамики звезд GitHub (Star Telemetry)
- **Назначение**: Визуализация роста популярности репозитория.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:starchart repo="Kazinagg/readme-kit" title="TELEMETRY // STAR GROWTH" style="modern" theme="modern-clean" -->
  ```
- **Параметры**:
  - `repo` (str): Репозиторий GitHub в формате `owner/repo`.
  - `title` (str): Заголовок графика.
  - `current` (int): Текущее количество звезд.
  - `delta` (str): Изменение за период.

---

### 15. `profile` — Карточка разработчика (Profile HUD Card)
- **Назначение**: Презентация автора проекта или мейнтейнера.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:profile name="CYBER_ARCHITECT" role="SYSTEM SPECIALIST" bio="Building modular pixel and vector HUD experiences" status="ONLINE" location="TOKYO / NET" badge="CORE_DEV" style="pixel" theme="cyberpunk" -->
  ```
- **Параметры**:
  - `name` (str): Имя или никнейм разработчика.
  - `role` (str): Роль / специализация.
  - `bio` (str): Краткая биография.
  - `status` (str): Статус активности (`ONLINE`, `BUSY`, `AWAY`).
  - `location` (str): Локация.
  - `badge` (str): Квалификационный бейдж.

---

### 16. `social` — Социальная карточка OpenGraph (Social Preview Card)
- **Назначение**: Создание превью-карточки репозитория для соцсетей и GitHub.
- **Синтаксис директивы**:
  ```html
  <!-- pixel-kit:social title="PIXEL README KIT" subtitle="Modular Vector & Pixel HUD Components for GitHub" repo="Kazinagg/readme-kit" tags="PYTHON,SVG,STUDIO,GITHUB" style="pixel" theme="cyberpunk" -->
  ```
- **Параметры**:
  - `title` (str): Главное название проекта.
  - `subtitle` (str): Слоганы и краткое описание.
  - `repo` (str): Название репозитория.
  - `tags` (str): Список тегов через запятую.

---

## Блоки Tier 1 (все 5 тем: Cyberpunk / Tactical / Minimal / Modern / Sketch)

> Все 6 блоков поддерживают полную геометрию стилей `pixel` (`cyberpunk`, `tactical`, `minimal`), `modern` (`modern-clean`) и `sketch` (`rough-doodle`), а также режимы `auto`/`dark`/`light`/`transparent`/`gh`/`picture`.

### 17. `filetree` — Дерево проекта (Project Directory Tree)
- **Синтаксис (автоскан папки, ограничен папкой шаблона)**:
  ```html
  <!-- readme-kit:filetree style="modern" path="." depth="2" ignore="*.log" highlight="generator/components" title="PROJECT STRUCTURE" -->
  ```
- **Синтаксис (ручной ввод: отступы 2 пробела или вставка `├──`/`└──`)**:
  ```html
  <!-- readme-kit:filetree style="modern" title="PROJECT STRUCTURE" -->
  readme-kit/
  ├── generator/        # Core SVG engine
  │   └── compiler.py   # Directive compiler *
  └── README.md
  <!-- /readme-kit:filetree -->
  ```
- **Параметры**: `path`, `depth` (по умолчанию 2), `ignore`, `limit`, `title`, `root`, `highlight`, `max_rows` (по умолчанию 40).

### 18. `features` (алиас `bento`) — Сетка карточек фич (Bento Feature Grid)
```html
<!-- readme-kit:features style="modern" columns="3" title="WHY READMEKIT" -->
- icon="zap" title="Incremental Builds" desc="SHA-256 cache, 10–40 ms rebuilds" badge="FAST"
- icon="shield" title="Zero Dependencies" desc="Pure Python stdlib" span="2" highlight="true"
<!-- /readme-kit:features -->
```
- **Параметры**: `columns` (1–4), `title`, `subtitle`; у карточки: `icon`, `title`, `desc`, `badge`, `span` (1–2), `highlight`.

### 19. `flow` (алиас `architecture`) — Схема архитектуры и пайплайнов
```html
<!-- readme-kit:flow style="modern" layout="pipeline" title="BUILD PIPELINE" -->
- label="Template" sub="README.template.md" icon="file"
- label="Compiler" sub="directives → kwargs" icon="code" edge="parse"
- label="SVG Engine" sub="style × theme" icon="layers" highlight="true"
<!-- /readme-kit:flow -->
```
- Режим `layout="layers"`: строки `- layer="CORE" items="Compiler, Cache" highlight="true"`.
- **Параметры**: `layout` (`pipeline` | `layers`), `title`, `subtitle`, `animate` (`true` | `false`).

### 20. `benchmark` — Горизонтальный бар-чарт бенчмарков
```html
<!-- readme-kit:benchmark style="modern" title="INSTALL TIME" unit="s" lower_is_better="true" caption="Cold cache" -->
- label="uv" value="0.06" highlight="true"
- label="poetry" value="0.99"
- label="pip-sync" value="4.63"
<!-- /readme-kit:benchmark -->
```
- **Параметры**: `title`, `unit`, `lower_is_better` (`true`/`false`), `caption`, `compare` (`second`/`slowest`), `sort` (`none`/`asc`/`desc`).

### 21. `comparison` — Матрица сравнения
```html
<!-- readme-kit:comparison style="modern" title="HOW WE COMPARE" columns="ReadmeKit*,shields.io,Manual HTML" -->
- feature="Theme-aware SVG" values="yes,partial,no"
- feature="Cost" values="Free,Free,Free"
<!-- /readme-kit:comparison -->
```
- `*` после имени колонки подсвечивает «нашу» колонку. Значения: `yes`/`no`/`partial` или произвольный текст.

### 22. `repocard` — Карточки репозиториев (Pinned Projects Showcase)
```html
<!-- readme-kit:repocard style="modern" repos="Kazinagg/readme-kit,astral-sh/uv" columns="2" auto_fetch="true" clickable="true" -->
```
- Или контейнерная форма со строками `- repo="owner/name" desc="..." lang="Python" stars="1.6k" forks="142" license="MIT"`.
- **Параметры**: `repos`, `columns` (1–3), `auto_fetch` (`true`/`false` с офлайн-фолбэком), `clickable` (отдельный SVG в `<a href>` на каждую карточку).

### 23. `langs` — Полоса распределения языков (Language Breakdown Bar)
```html
<!-- readme-kit:langs repo="Kazinagg/readme-kit" auto_fetch="true" limit="6" title="LANGUAGES" -->
<!-- или локальный скан / ручной ввод: -->
<!-- readme-kit:langs path="." limit="6" title="LANGUAGES" -->
<!-- readme-kit:langs items="Python:64.2,TypeScript:21.5,CSS:8.8,HTML:5.5" -->
```
- **Параметры**: `items`, `repo`, `path` (с песочницей `root_dir`), `auto_fetch`, `limit` (хвост группируется в `Other`), `title`, `subtitle`.

### 24. `github-stats` — Статистика аккаунта GitHub
```html
<!-- readme-kit:github-stats username="Kazinagg" auto_fetch="true" title="GITHUB STATS" -->
```
- **Параметры**: `username`/`user`, `title`, `auto_fetch` (REST + GraphQL при `GITHUB_TOKEN`, детерминированный офлайн-фолбэк), ручные оверрайды `stars`, `commits`, `prs`, `issues`, `repos`, `streak`, `rank`.

### 25. `heatmap` — Тепловая карта активности (Contribution Heatmap)
```html
<!-- readme-kit:heatmap username="Kazinagg" weeks="26" title="CONTRIBUTION HEATMAP" auto_fetch="true" -->
```
- **Параметры**: `username`/`user`, `weeks` (12–52, по умолчанию 26), `auto_fetch`, ручные оверрайды `total`, `streak`.

### 26. `mockup` (алиас `showcase`) — Рамка для скриншотов и демо
```html
<!-- readme-kit:mockup type="browser" url="https://app.example.com" image="docs/demo.png" caption="Live Studio" -->
<!-- readme-kit:mockup type="before-after" before="old.png" after="new.png" before_label="BEFORE" after_label="AFTER" -->
```
- Поддерживает контейнерную форму (`<!-- readme-kit:mockup ... --> ... <!-- /readme-kit:mockup -->`) и режимы `browser` / `terminal` / `before-after`.
- **Совместимость с GitHub Camo**: в компиляторе оборачивает реальные `<img>` в HTML-таблицу с верхним/нижним SVG-кэпом; в CLI / MCP / Studio / Gallery рендерится цельный векторный превью-SVG (`part="full"`).

### 27. `navbar` — Панель навигации и переключатель языков (i18n)
```html
<!-- readme-kit:navbar items="Overview*:#overview,Install:#install,Docs:https://example.com,FAQ:#faq" -->
<!-- readme-kit:navbar type="i18n" items="EN*:README.md,RU:README.ru.md,中文:README.zh.md" -->
```
- `*` отмечает активный пункт. По умолчанию `clickable="true"` (компилятор эмитит отдельные `<a href><img/></a>`); `clickable="false"` рендерит цельную полосу.

### 28. `badges` — Групповая лента бейджей (Auto Badge Strip)
```html
<!-- readme-kit:badges repo="Kazinagg/readme-kit" items="stars,forks,version,license,docs:ready" clickable="true" -->
```
- Поддерживает встроенные GitHub-метрики (`stars`, `forks`, `version`, `release`, `license`, `issues`, `watchers`) и кастомные пары `label:value:url` / `label:value`.

### 29. `steps` — Пошаговый Quick Start (Numbered Stepper)
```html
<!-- readme-kit:steps layout="horizontal" title="QUICK START" -->
- num="01" title="Install" cmd="pip install readme-kit" desc="Zero-dependency package"
- num="02" title="Init" cmd="readme-kit init --type modern" desc="Scaffold template"
- num="03" title="Compile" cmd="readme-kit compile README.template.md" desc="Generate SVGs"
<!-- /readme-kit:steps -->
```
- Режим `horizontal` поддерживает до 4 шагов в ряд (при >4 автоматически переключается в `vertical`).
