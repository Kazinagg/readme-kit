<div id="top"></div>

# Тест: подбор интенсивности `Color-Matched Seam` и компактных футеров (ветка `test`)

> Старые варианты убраны. Здесь две сфокусированные подборки:
> 1. **1.3a–1.3e** — интенсивность акцента на шве верхней крышки `Color-Matched Seam` (все с 0px стыком через `clipPath` и переходом рамки в `#30363d` / `#d0d7de`).
> 2. **2.1–2.6** — максимально компактный футер без огромных отступов `<hr>` (на GitHub у `<hr>` жёстко задано `margin: 24px 0; height: 4px;` — это сразу +52px пустоты).
>
> Основная ветка `main` не затронута.

## Сводная таблица

| № | Вариант | Описание |
| :-: | :--- | :--- |
| **1.3a** | Pure Neutral | Без цветного акцента снизу; только переход рамки в цвет GitHub + микро-блик сверху |
| **1.3b** | Ultra-Subtle (`0.22`, `1px`) | Едва заметный приглушённый градиентный штрих |
| **1.3c** | Soft Muted (`0.35`, `1px`) | Сбалансированный спокойный акцент |
| **1.3d** | Center Whisper (`0.32`, `1px`) | Мягкое свечение только по центру, углы полностью нейтральные |
| **1.3e** | Reference (`0.55`, `1.5px`) | Предыдущий вариант 1.3 для прямого сравнения |
| **2.1** | Голый `<sub>` справа | Без `<hr>` — сразу под контентом, минимальная высота |
| **2.2** | Голый `<sub>` по центру | Без `<hr>` — по центру, минимальная высота |
| **2.3** | 1px SVG-линия + `<sub>` справа | Нулевые отступы разделителя (`test-footer-hairline.svg`, `2px` высота) |
| **2.4** | Единая SVG-полоса `20px` внутри `<td>` | Линия + статус слева + `▲ RETURN TO TOP` справа в одном SVG |
| **2.5** | Компактная 2-я строка `<tr>` (справа) | 0px стык + нативный 1px разделитель и лёгкий фон `tr:nth-child(2n)` |
| **2.6** | Компактная 2-я строка `<tr>` (по центру) | Только ссылка `▲ RETURN TO TOP`, ультра-минимализм |

---

## Часть 1: Верх `Color-Matched Seam` — интенсивность акцента

### 1.3a Pure Neutral (без цветного акцента)

<div><img src="assets/generated/test-top-seam-neutral.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Только переход боковых границ в `#30363d` / `#d0d7de` и едва заметный внутренний блик сверху (`opacity="0.08"`).

```bash
readme-kit compile
```

</td>
</tr>
</table>

---

### 1.3b Ultra-Subtle (`opacity="0.22"`, `1px`)

<div><img src="assets/generated/test-top-seam-subtle.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Едва заметный приглушённый акцент `1px` с плавным затуханием к углам.

```bash
readme-kit compile
```

</td>
</tr>
</table>

---

### 1.3c Soft Muted (`opacity="0.35"`, `1px`)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Спокойный сбалансированный акцент — заметнее, чем `0.22`, но не отвлекает от контента.

```bash
readme-kit compile
```

</td>
</tr>
</table>

---

### 1.3d Center Whisper (`opacity="0.32"`, `1px`, только по центру)

<div><img src="assets/generated/test-top-seam-center.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Мягкий акцентный штрих сосредоточен по центру (`x=120..730`), а углы полностью нейтральные.

```bash
readme-kit compile
```

</td>
</tr>
</table>

---

### 1.3e Reference — предыдущий 1.3 (`opacity="0.55"`, `1.5px`)

<div><img src="assets/generated/test-top-seam-fade.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Предыдущая версия для наглядного сравнения интенсивности и толщины.

```bash
readme-kit compile
```

</td>
</tr>
</table>

---

## Часть 2: Максимально компактный встроенный футер

Во всех примерах сверху используется `1.3c` (`test-top-seam-muted.svg`). Ни в одном примере нет `<hr>` — именно он давал огромные `margin: 24px 0` и толщину `4px`.

### 2.1 Без `<hr>` — голый `<sub>` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div align="right"><sub><code>MODERN // READY</code> · <a href="#top">▲ Top</a></sub></div>

</td>
</tr>
</table>

---

### 2.2 Без `<hr>` — голый `<sub>` по центру

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div align="center"><sub><code>MODERN // READY</code> &nbsp;·&nbsp; <a href="#top">▲ RETURN TO TOP</a></sub></div>

</td>
</tr>
</table>

---

### 2.3 Ультра-тонкая 1px SVG-линия (`test-footer-hairline.svg`) + `<sub>` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><img src="assets/generated/test-footer-hairline.svg" align="left" width="100%" /></div>
<div align="right"><sub><code>MODERN // READY</code> · <a href="#top">▲ Top</a></sub></div>

</td>
</tr>
</table>

---

### 2.4 Единая ультра-компактная 20px SVG-полоса внутри `<td>`

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-footer-compact-bar.svg" align="left" width="100%" /></a></div>

</td>
</tr>
</table>

---

### 2.5 Компактная 2-я строка `<tr>` с `<sub>` справа (`0px` стык + нативный 1px разделитель)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

</td>
</tr>
<tr>
<td align="right"><sub><code>MODERN // READY</code> · <a href="#top">▲ Top</a></sub></td>
</tr>
</table>

---

### 2.6 Компактная 2-я строка `<tr>` с `<sub>` по центру (только ссылка)

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

</td>
</tr>
<tr>
<td align="center"><sub><a href="#top">▲ RETURN TO TOP</a></sub></td>
</tr>
</table>
