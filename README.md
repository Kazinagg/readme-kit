<div id="top"></div>

# Тест: вариации наполнения для `F4` (18px) и `F1` (14px)

> Во всех примерах:
> - Сверху **`1.3c Soft Muted`** ([test-top-seam-muted.svg](assets/generated/test-top-seam-muted.svg)) с `align="left"` (`0px` стык, без скроллбара).
> - Внутри `<td>` **без `align="left"`** (скроллбара нет, `scrollWidth === clientWidth`).
> - Ветка `main` не затронута.

## Сводная таблица

| № | Семейство | Высота | Наполнение |
| :-: | :---: | :-: | :--- |
| **F4-1** | F4 (акцент `1.3c`) | `18px` | `● MODERN // READY` слева · `▲ RETURN TO TOP` справа |
| **F4-2** | F4 (акцент `1.3c`) | `18px` | `● ONLINE` слева · `UTF-8 · MARKDOWN · AUTO-THEME` по центру · `▲ TOP` справа |
| **F4-3** | F4 (акцент `1.3c`) | `18px` | По центру: `· ▲ RETURN TO TOP ·` |
| **F4-4** | F4 (акцент `1.3c`) | `18px` | Справа: `STATUS: NOMINAL` + мини-pill `▲ TOP` |
| **F4-5** | F4 (акцент `1.3c`) | `18px` | DevTools-стиль: `✓ READY · v5.2` слева · `↑ BACK TO TOP` справа |
| **F1-1** | F1 (нейтральный) | `14px` | `MODERN // READY` слева · `▲ TOP` справа |
| **F1-2** | F1 (нейтральный) | `14px` | По центру: `↑ BACK TO TOP` |
| **F1-3** | F1 (нейтральный) | `14px` | `● READY` слева · `↑ TOP` справа |
| **F1-4** | F1 (нейтральный) | `14px` | Только справа: `MODERN // READY · ↑ TOP` |
| **F1-5** | F1 (нейтральный) | `14px` | `EOF // SECTION` слева · `· · ·` по центру · `↑ TOP` справа |

---

## Часть 1 — Вариации наполнения для `F4` (18px, с мягким акцентом `1.3c`)

### F4-1 — Split: LED-точка + статус слева, `▲ RETURN TO TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-2 — Three-zone: статус слева, метаданные по центру, `▲ TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-threezone.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-3 — Centered: только `· ▲ RETURN TO TOP ·` по центру

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-centered.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-4 — Right-aligned: статус + мини-pill `▲ TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-right-pill.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F4-5 — DevTools: `✓ READY · v5.2` слева, `↑ BACK TO TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f4-devtools.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

## Часть 2 — Вариации наполнения для `F1` (14px, ультра-тонкий нейтральный)

### F1-1 — Split: `MODERN // READY` слева, `▲ TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-split.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-2 — Centered: только `↑ BACK TO TOP`

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-centered.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-3 — LED + arrow: `● READY` слева, `↑ TOP` справа

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-led-arrow.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-4 — Right-only: `MODERN // READY · ↑ TOP`

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-right-only.svg" width="100%" /></a></div>

</td>
</tr>
</table>

---

### F1-5 — End-marker: `EOF // SECTION` · `· · ·` · `↑ TOP`

<div><img src="assets/generated/test-top-seam-muted.svg" align="left" width="100%" /></div>
<table width="100%">
<tr>
<td width="2000">

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown.

```bash
readme-kit compile
```

<div><a href="#top"><img src="assets/generated/test-f1-end-marker.svg" width="100%" /></a></div>

</td>
</tr>
</table>
