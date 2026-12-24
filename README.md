<div id="top"></div>

# Тест: исправление скроллбара и тонкие футеры (`1.3c` Soft Muted сверху)

> **Причина горизонтального скроллбара найдена и исправлена:**
> Атрибут `align="left"` внутри `<td>` заставляет GitHub добавлять `padding-right: 20px` + `box-sizing: content-box` к `<img>`. При `width="100%"` картинка внутри ячейки (`810px` контента) становилась `830px` + padding, распирая таблицу до **`844px > 838px` (`+6px` overflow)**.
>
> **Решение:**
> - На **верхней крышке** (вне таблицы) оставляем `align="left"` — там `overflow` нет и стык ровно **`0px`**.
> - Внутри `<td>` **убираем `align="left"`** — скроллбар исчезает полностью (`838 / 838`).
>
> Во всех примерах сверху используется **`1.3c Soft Muted`** ([test-top-seam-muted.svg](assets/generated/test-top-seam-muted.svg)). Ветка `main` не затронута.

## Сводная таблица

| № | Футер | Высота viewBox | `align` внутри `<td>` | Особенность |
| :-: | :--- | :-: | :-: | :--- |
| **F0** | Без футера (эталон) | — | — | Для сравнения минимального нижнего отступа |
| **F1** | Slim 14px (стандарт) | `14px` | нет | 1px разделитель + статус слева + `▲ TOP` справа |
| **F2** | Slim 14px (`align="bottom"`) | `14px` | `bottom` | Проверка: убирает ли `align="bottom"` ~3–4px inline-зазор снизу БЕЗ скроллбара |
| **F3** | Slim 16px с LED-точкой | `16px` | `bottom` | Затухающая линия + зелёная LED-точка + `▲ RETURN TO TOP` |
| **F4** | Slim 18px с мягким акцентом `1.3c` | `18px` | `bottom` | Тот же приглушённый градиент, что и у верхней крышки `1.3c` |
| **F5** | Slim 14px без линии | `14px` | `bottom` | Ультра-минималистичный текст справа без разделительной линии |
| **F6** | Slim 16px с мини-пилюлей | `16px` | `bottom` | Тонкая линия + мини-pill `▲ TOP` справа |

---

### F0 — Для сравнения: без футера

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
</table>

---

### F1 — Slim 14px (без `align`, стандарт)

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-14.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F2 — Slim 14px с `align="bottom"`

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-14.svg" align="bottom" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F3 — Slim 16px с LED-точкой статуса (`align="bottom"`)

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-16.svg" align="bottom" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4 — Slim 18px в стиле шапки `1.3c` с мягким акцентом (`align="bottom"`)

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-18-accent.svg" align="bottom" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F5 — Slim 14px без разделительной линии (`align="bottom"`)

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-14-clean.svg" align="bottom" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F6 — Slim 16px с мини-пилюлей `▲ TOP` справа (`align="bottom"`)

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

<div><a href="#top"><img src="assets/generated/test-footer-slim-16-pill.svg" align="bottom" width="100%" /></a></div>

</td>
</tr>
</table>
