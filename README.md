# Тест: варианты целостного Modern-окна на GitHub (ветка `test`)

> Эта ветка создана специально для сравнения 10 способов обойти вертикальные отступы GitHub Markdown (`.markdown-body`) вокруг SVG-крышек Modern-окна (`test-modern-top.svg` / `test-modern-bottom.svg` и скруглённые `test-modern-pill-*.svg`).
> Основная ветка `main` не затронута.

## Сводная таблица вариантов

| № | Подход | Таблица? | Что пытается обойти | Ожидаемый зазор сверху / снизу |
| :-: | :--- | :-: | :--- | :--- |
| **0** | Baseline (`<img>` + `<table>` + `<img>` с пустыми строками) | Да | Эталон, как сейчас на `main` | ~16px сверху (`<p>`), ~16px снизу (`table`) |
| **1** | `<table>` + `<caption>`, без нижней крышки | Да | `<caption>` разрешён GitHub, без рамок и padding `<td>`, убирает `<p>` | ~4px сверху (inline descender), нет снизу |
| **2** | `<table>` + `<caption><img align="left" width="100%" /></caption>`, без нижней крышки | Да | BFC-трюк: `align="left"` (`float: left`) убирает ~4px inline-зазор под картинкой | **0px** сверху, нет снизу |
| **3** | `<caption><img align="left" /></caption>` сверху + `<div><img bottom></div>` снизу | Да | Бесшовный верх через `<caption>` + нижняя крышка сразу после `</table>` | **0px** сверху, ~16px снизу (`table margin-bottom`) |
| **4** | `<div><img top></div>` + `<table>` + `<div><img bottom></div>` (без пустых строк) | Да | Убирает обёртку `<p>` вокруг картинок | ~0–4px сверху, ~16px снизу (`table`) |
| **5** | Единый `<blockquote>` (без таблицы) | Нет | Объединяет верх, контент и низ левой акцентной полосой; `:first-child`/`:last-child` сбрасывают margin | Минимальные, всё визуально внутри одной цитаты |
| **6** | Открытая SaaS-секция с `<div>`-крышками (без таблицы) | Нет | Убирает стенки и margin таблицы целиком | Зазоры только от блочных элементов контента |
| **7** | `<figure>` + `<table>` + `<figcaption>` | Да | Семантическая обёртка; проверка реакции GitHub sanitizer на `<figure>`/`<figcaption>` | Зависит от дефолтных margin `<figure>` |
| **8** | `<details open>` — сворачиваемое окно (без таблицы) | Нет | Контейнер `<details>` без рамок таблицы, с нативным сворачиванием | Без двойных рамок, аккуратный блок |
| **9** | Плавающие полностью скруглённые плашки (`rx=10` на всех 4 углах) + `<table>` | Да | Не прячет отступы GitHub, а делает их намеренным дизайном (toolbar + card + status bar) | Нативные ~16px выглядят как осознанный gap |

---

## Вариант 0 (Baseline — текущий на `main`)

Пустые строки вокруг `<table>` заставляют Markdown оборачивать `<img>` в `<p>` (`margin-bottom: 16px`), а сама таблица добавляет `margin-bottom: 16px`.

<img src="assets/generated/test-modern-top.svg" width="100%" />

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

<img src="assets/generated/test-modern-bottom.svg" width="100%" />

---

## Вариант 1 (`<table>` + `<caption>`, без нижней крышки)

`<caption>` разрешён санитайзером GitHub, не получает `border` и `padding` от `td`, и убирает обёртку `<p>` с её `margin-bottom: 16px`. Отказ от нижней крышки убирает нижний зазор `table margin-bottom: 16px` — получается чистая карточка в духе macOS / Linear.

<table width="100%">
<caption><img src="assets/generated/test-modern-top.svg" width="100%" /></caption>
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

## Вариант 2 (`<table>` + `<caption><img align="left" width="100%" /></caption>`, без нижней крышки — 0px BFC-трюк)

То же, что и Вариант 1, но атрибут `align="left"` превращает `<img>` в block-level float (`float: left`), убирая ~4px зазор для descender'ов строки, а `display: table-caption` создаёт BFC и удерживает float внутри себя.

<table width="100%">
<caption><img src="assets/generated/test-modern-top.svg" align="left" width="100%" /></caption>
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

## Вариант 3 (`<caption><img align="left" /></caption>` сверху + `<div><img bottom></div>` снизу)

Бесшовная верхняя крышка внутри `<caption>` с `align="left"` и нижняя крышка сразу под `</table>` внутри `<div>` (без пустой строки).

<table width="100%">
<caption><img src="assets/generated/test-modern-top.svg" align="left" width="100%" /></caption>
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
<div><img src="assets/generated/test-modern-bottom.svg" width="100%" /></div>

---

## Вариант 4 (`<div>` без пустых строк вокруг `<table>`, без `<p>`)

Использование `<div>` вместо пустых строк не даёт Markdown обернуть `<img>` в `<p>`.

<div><img src="assets/generated/test-modern-top.svg" width="100%" /></div>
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
<div><img src="assets/generated/test-modern-bottom.svg" width="100%" /></div>

---

## Вариант 5 (Без таблицы — единый `<blockquote>`)

Все три части (верхняя крышка, Markdown-контент и нижняя крышка) находятся внутри одной цитаты `>`. GitHub связывает их единой левой полосой `border-left` и обнуляет внешние отступы у `:first-child` и `:last-child`.

> <img src="assets/generated/test-modern-top.svg" width="100%" />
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
> <img src="assets/generated/test-modern-bottom.svg" width="100%" />

---

## Вариант 6 (Без таблицы — открытая SaaS-секция с `<div>`-крышками)

Чистая открытая секция без боковых границ `<table>`: верхняя и нижняя крышки задают визуальные границы модуля, а контент дышит свободно на ширине документа.

<div><img src="assets/generated/test-modern-top.svg" width="100%" /></div>

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><img src="assets/generated/test-modern-bottom.svg" width="100%" /></div>

---

## Вариант 7 (`<figure>` + `<table>` + `<figcaption>`)

Проверка, как GitHub рендерит семантическую обёртку `<figure>` вокруг таблицы с `<figcaption>` в роли нижней крышки.

<figure>
<div><img src="assets/generated/test-modern-top.svg" width="100%" /></div>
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
<figcaption><img src="assets/generated/test-modern-bottom.svg" width="100%" /></figcaption>
</figure>

---

## Вариант 8 (`<details open>` — сворачиваемое окно без таблицы)

Нативный интерактивный контейнер GitHub без таблицы.

<details open>
<summary><b>CORE // MODERN WINDOW</b></summary>

<div><img src="assets/generated/test-modern-top.svg" width="100%" /></div>

### CORE // MODERN WINDOW

Контент внутри окна остаётся полноценным копируемым Markdown:

- Заголовки, списки и ссылки рендерятся нативно.
- Код удобно копировать кнопкой GitHub.
- SVG-крышки адаптируются к светлой и тёмной теме (`mode="auto"`).

```bash
readme-kit init --category repo --type modern --title "MY-MODERN-LIB"
readme-kit compile
```

<div><img src="assets/generated/test-modern-bottom.svg" width="100%" /></div>

</details>

---

## Вариант 9 (Полностью скруглённые «плавающие» плашки `rx=10` + `<table>`)

Вместо борьбы с отступами GitHub — превращаем их в осознанный дизайн: верхняя и нижняя плашки скруглены со всех 4 углов (`rx="10"`) и выглядят как плавающий toolbar + карточка контента + status bar.

<img src="assets/generated/test-modern-pill-top.svg" width="100%" />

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

<img src="assets/generated/test-modern-pill-bottom.svg" width="100%" />
