<div id="top"></div>

# Тест: разное наполнение ВНУТРИ таблицы для `F4` (18px) и `F1` (14px)

> Проверяем, как смотрятся и как отступают отступы **разных типов Markdown-контента** внутри окна:
> - Сверху во всех примерах: **`1.3c Soft Muted`** ([test-top-seam-muted.svg](assets/generated/test-top-seam-muted.svg)) с `align="left"` (`0px` стык).
> - Снизу в **Части 1 (`F4`)**: [test-f4-split.svg](assets/generated/test-f4-split.svg) (`18px`, с мягким акцентом `1.3c`).
> - Снизу в **Части 2 (`F1`)**: [test-f1-split.svg](assets/generated/test-f1-split.svg) (`14px`, ультра-тонкий нейтральный).
> - Внутри `<td>` **без `align="left"`**, чтобы не появлялся горизонтальный скроллбар.
> - Ветка `main` не затронута.

## Сводная таблица сценариев

| Сценарий | Контент внутри окна | В `F4` (18px) | В `F1` (14px) |
| :-: | :--- | :-: | :-: |
| **1** | Короткий текст (1–2 абзаца + inline code) | F4-1 | F1-1 |
| **2** | Списки и чеклист задач (`- [x]` / `- [ ]`) | F4-2 | F1-2 |
| **3** | Вложенная 4-колоночная Markdown-таблица | F4-3 | F1-3 |
| **4** | Блок кода (Python + Bash) | F4-4 | F1-4 |
| **5** | Цитата и GitHub Alert (`> [!TIP]`) | F4-5 | F1-5 |
| **6** | Полный боевой блок (заголовок + текст + список + таблица + код) | F4-6 | F1-6 |

---

## Часть 1 — `F4` (18px, мягкий акцент `1.3c`)

### F4-1 — Короткий текст (1–2 абзаца)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

**ReadmeKit** генерирует детерминированные адаптивные SVG-компоненты для репозиториев и профилей на GitHub без внешних зависимостей.

Поддерживается автоматическое переключение `mode="auto"` между светлой и тёмной темой через `@media (prefers-color-scheme: dark)`.

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-2 — Списки и чеклист задач

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

#### План релиза `v5.3`
- Верхний стык `0px` через `clipPath` и `Color-Matched Seam` (`1.3c`).
- Полное удаление горизонтального скроллбара внутри `<td>`.

- [x] Перенести Modern-окна на схему `Direct Capping`
- [x] Подобрать приглушённую интенсивность акцента
- [ ] Закрепить финальный футер в `generator/compiler.py`

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-3 — Вложенная Markdown-таблица

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

| Подсистема | Протокол | Статус | Задержка |
| :--- | :--- | :--- | :--- |
| **SVG Engine** | `STDLIB PURE` | `● READY` | `12 ms` |
| **Theme Engine** | `CSS_VARS_MEDIA` | `● AUTO` | `0.0 ms` |
| **Camo Cache** | `SHA-256 HASH` | `● IMMUNE` | `0.02 s` |
| **Web Studio** | `PYODIDE WASM` | `● LIVE` | `< 50 ms` |

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-4 — Блок кода (Python + Bash)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

```python
from generator.components import generate_frame

svg = generate_frame(
    style="modern",
    theme="modern-clean",
    title="CORE // MODERN WINDOW",
    tag="[V5.2]",
)
```

```bash
readme-kit sync --bust-cache
```

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-5 — Цитата и GitHub Alert (`> [!TIP]`)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

> Весь текст внутри окна остаётся живым и копируемым Markdown — в отличие от цельной растровой или SVG-карточки.

> [!TIP]
> Не ставьте `align="left"` на `<img>` внутри ячейки `<td>`: GitHub добавляет `padding-right: 20px`, что вызывает горизонтальный скроллбар.

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-6 — Полный боевой блок (смешанный контент)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### [SPEC] Архитектура подсистем ReadmeKit

Единый контейнер для документации репозитория:

- **Ортогональность**: стиль (`pixel` / `modern` / `sketch`) независим от цветовой палитры.
- **Адаптивность**: единый SVG-файл под Dark и Light темы GitHub.

| Компонент | Формат | Режим |
| :--- | :--- | :--- |
| **Window Top** | `SVG 850×36` | `1.3c Soft Muted` |
| **Window Body** | `GFM HTML/MD` | `table width=100%` |
| **Window Footer** | `SVG 850×18` | `F4 Split` |

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

## Часть 2 — `F1` (14px, ультра-тонкий нейтральный)

### F1-1 — Короткий текст (1–2 абзаца)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

**ReadmeKit** генерирует детерминированные адаптивные SVG-компоненты для репозиториев и профилей на GitHub без внешних зависимостей.

Поддерживается автоматическое переключение `mode="auto"` между светлой и тёмной темой через `@media (prefers-color-scheme: dark)`.

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-2 — Списки и чеклист задач

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

#### План релиза `v5.3`
- Верхний стык `0px` через `clipPath` и `Color-Matched Seam` (`1.3c`).
- Полное удаление горизонтального скроллбара внутри `<td>`.

- [x] Перенести Modern-окна на схему `Direct Capping`
- [x] Подобрать приглушённую интенсивность акцента
- [ ] Закрепить финальный футер в `generator/compiler.py`

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-3 — Вложенная Markdown-таблица

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

| Подсистема | Протокол | Статус | Задержка |
| :--- | :--- | :--- | :--- |
| **SVG Engine** | `STDLIB PURE` | `● READY` | `12 ms` |
| **Theme Engine** | `CSS_VARS_MEDIA` | `● AUTO` | `0.0 ms` |
| **Camo Cache** | `SHA-256 HASH` | `● IMMUNE` | `0.02 s` |
| **Web Studio** | `PYODIDE WASM` | `● LIVE` | `< 50 ms` |

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-4 — Блок кода (Python + Bash)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

```python
from generator.components import generate_frame

svg = generate_frame(
    style="modern",
    theme="modern-clean",
    title="CORE // MODERN WINDOW",
    tag="[V5.2]",
)
```

```bash
readme-kit sync --bust-cache
```

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-5 — Цитата и GitHub Alert (`> [!TIP]`)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

> Весь текст внутри окна остаётся живым и копируемым Markdown — в отличие от цельной растровой или SVG-карточки.

> [!TIP]
> Не ставьте `align="left"` на `<img>` внутри ячейки `<td>`: GitHub добавляет `padding-right: 20px`, что вызывает горизонтальный скроллбар.

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-6 — Полный боевой блок (смешанный контент)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### [SPEC] Архитектура подсистем ReadmeKit

Единый контейнер для документации репозитория:

- **Ортогональность**: стиль (`pixel` / `modern` / `sketch`) независим от цветовой палитры.
- **Адаптивность**: единый SVG-файл под Dark и Light темы GitHub.

| Компонент | Формат | Режим |
| :--- | :--- | :--- |
| **Window Top** | `SVG 850×36` | `1.3c Soft Muted` |
| **Window Body** | `GFM HTML/MD` | `table width=100%` |
| **Window Footer** | `SVG 850×14` | `F1 Split` |

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>
