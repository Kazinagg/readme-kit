<div id="top"></div>

# Тест: исправляем 1px угол сверху и выбираем лучший низ Modern-окна (ветка `test`)

> Старые эксперименты (0–16) убраны. Здесь оставлены только реально работающие на GitHub конструкции с 0px верхним стыком (`<div><img align="left" width="100%" /></div>` прямо перед `<table width="100%">`).
> Основная ветка `main` не затронута.

## Почему появлялся 1px зазор на углу

В текущем `_generate_modern_frame` контур нарисован с отступом `x=1..849` внутри `viewBox="0 0 850"` (половина `stroke-width="1.2"` оставляет микрозазор до краёв `0` и `850`), плюс снизу идёт отдельная закрывающая линия `y=36` поверх верхней границы таблицы GitHub.

## Сводная таблица

| № | Вариант | Что решает |
| :-: | :--- | :--- |
| **1.1** | Exact Edge Flush (`x=0.5..849.5`, открытый низ) | Сдвигает обводку к самому краю SVG и убирает двойную линию снизу |
| **1.2** | Full-Bleed Inner Stroke (`clipPath` по `0..850`, открытый низ) | Полностью исключает субпиксельный зазор на любых зумах и DPR |
| **1.3** | Color-Matched Seam (переход цвета рамки в `#30363d` / `#d0d7de`) | Растворяет стык с родной рамкой GitHub + мягкий акцентный блик |
| **1.4** | Inset Tab + полноширинная акцентная база 2px | Не прячет угол, а намеренно обыгрывает его как ступенчатую шапку |
| **2.1** | Низ: без нижней крышки | Чистая карточка в духе macOS / Linear (0px верх, ничего лишнего снизу) |
| **2.2** | Низ: 2-я строка `<tr>` — нативный статус-бар | **0px стык снизу!** Использует штатный `tr:nth-child(2n)` и рамку таблицы |
| **2.3** | Низ: 2-я строка `<tr>` — компактная SVG pill-кнопка | **0px стык снизу + фирменный Modern pill** внутри строки футера |
| **2.4** | Низ: встроенный футер в том же `<td>` (`<hr>` + `<sub>`) | Единая ячейка без тонирования второй строки |
| **2.5** | Низ: плавающая плашка `rx=10` под таблицей | Нативный `margin-bottom: 16px` таблицы выглядит как осознанный gap |
| **2.6** | Без таблицы вообще (`<blockquote>`) | Единая левая акцентная полоса объединяет верх, контент и низ |

---

## Часть 1: Верхний стык — исправляем 1px расхождение на углах

### 1.1 Exact Edge Flush (`x=0.5..849.5`, открытый низ)

Заливка растянута на `0..850`, обводка вынесена на `x=0.5..849.5`, нижняя закрывающая линия убрана (её роль выполняет верхняя граница самой таблицы GitHub).

<div><img src="assets/generated/test-top-flush-open.svg" align="left" width="100%" /></div>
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
</table>

---

### 1.2 Full-Bleed Inner Stroke (`clipPath` по `0..850`, открытый низ)

Внешняя половина толстой обводки (`stroke-width="2.2"`) обрезана по `clipPath` точно по границам `0..850`. Внутренние `1.1px` всегда лежат вплотную к `[0.0, 1.1]` и `[848.9, 850.0]` без субпиксельного зазора при любом масштабе и DPI.

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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
</table>

---

### 1.3 Color-Matched Seam (переход цвета рамки в `#30363d` / `#d0d7de` + акцентный блик)

Та же `clipPath`-геометрия, что в 1.2, но боковые линии вертикальным градиентом переходят в точный цвет рамки таблицы GitHub (`#30363d` в Dark / `#d0d7de` в Light), а внизу добавлен мягкий градиентный блик.

<div><img src="assets/generated/test-top-seam-fade.svg" align="left" width="100%" /></div>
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
</table>

---

### 1.4 Обыграть угол: Inset Tab + полноширинная акцентная база 2px

Вместо попытки идеально совместить два скруглённых края — шапка намеренно утоплена на `10px` по бокам и опирается на полноширинную градиентную полосу `2px`, которая визуально «прижимает» таблицу.

<div><img src="assets/generated/test-top-inset-tab.svg" align="left" width="100%" /></div>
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
</table>

---

## Часть 2: Варианты оформления НИЗА окна

Во всех примерах сверху используется `test-top-fullbleed.svg` (вариант 1.2), чтобы оценивать именно низ окна.

### 2.1 Без нижней крышки (чистая карточка macOS / Linear)

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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
</table>

---

### 2.2 Вторая строка `<tr>` — нативный статус-бар (0px стык!)

Вторая строка таблицы получает нативный слегка тонированный фон GitHub (`tr:nth-child(2n)`) и чёткий 1px разделитель — выглядит как встроенный футер SaaS-карточки без единого лишнего зазора.

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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
<td align="center"><sub><code>MODERN // READY</code> &nbsp;·&nbsp; <a href="#top">▲ RETURN TO TOP</a></sub></td>
</tr>
</table>

---

### 2.3 Вторая строка `<tr>` — компактная Modern SVG pill-кнопка по центру (0px стык + фирменный стиль!)

То же самое, что 2.2, но внутри футер-строки лежит компактный SVG pill фиксированного размера (`220×24`), поэтому штатные `padding: 6px 13px` работают **на пользу** дизайну, как аккуратные внутренние отступы статус-бара.

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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
<td align="center"><a href="#top"><img src="assets/generated/test-bottom-chip.svg" width="220" /></a></td>
</tr>
</table>

---

### 2.4 Встроенный футер внутри того же `<td>` через `<hr>` + `<sub>`

Одна строка без тонирования `tr:nth-child(2n)`: аккуратная тонкая линия `<hr>` и ссылка справа.

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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

<hr />
<div align="right"><sub><code>MODERN // READY</code> &nbsp;·&nbsp; <a href="#top">▲ RETURN TO TOP</a></sub></div>

</td>
</tr>
</table>

---

### 2.5 Плавающая полностью скруглённая плашка `rx=10` под таблицей

Если нужна полноширинная нижняя SVG-плашка под таблицей — все 4 угла скруглены (`rx="10"`), чтобы нативный `margin-bottom: 16px` таблицы воспринимался как осознанный отступ до отдельного status bar.

<div><img src="assets/generated/test-top-fullbleed.svg" align="left" width="100%" /></div>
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
</table>
<div><img src="assets/generated/test-modern-pill-bottom.svg" width="100%" /></div>

---

### 2.6 Без таблицы вообще (`<blockquote>`)

Отказ от `<table>`: единая левая полоса цитаты объединяет верхнюю крышку, живой Markdown и нижнюю плашку.

> <div><img src="assets/generated/test-top-fullbleed.svg" width="100%" /></div>
>
> ### CORE // MODERN WINDOW
>
> Контент внутри окна остаётся полноценным копируемым Markdown:
>
> - Заголовки, списки и ссылки рендерятся нативно.
> - Код удобно копировать кнопкой GitHub.
> - SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).
>
> ```bash
> readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
> readme-kit compile
> ```
>
> <div><img src="assets/generated/test-modern-pill-bottom.svg" width="100%" /></div>
