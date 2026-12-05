# Web rendering

`sleepydocs/render.py` turns a document into a JSON payload for the web app.
Each kind maps to one display mode:

| Kind   | Mode    | How                                                              |
| ------ | ------- | ---------------------------------------------------------------- |
| `md`   | `html`  | Python-Markdown → HTML fragment, injected into the page          |
| `epub` | `html`  | sleepyconvert EPUB → HTML (cached), `<body>` injected            |
| `txt`  | `text`  | Raw text, shown in a `<pre>`                                     |
| `pdf`  | `frame` | `/raw/…` in an iframe: the browser's own PDF viewer              |
| `html` | `frame` | `/raw/…` in a sandboxed iframe: the page's own styles and script |

## Markdown

Extensions: `extra` (tables, fenced code, footnotes, attribute lists, …),
`sane_lists`, `toc` (heading ids), `admonition` (`!!! note`), and `codehilite`
(Pygments; colours come from `.highlight` rules in `app.css`).

## Sanitizing and link rewriting (`rewriteForWeb`)

Injected HTML is cleaned: `<script>`, `<style>`, `<iframe>` and similar are
removed, as are `on*` attributes and `javascript:` URLs.

Relative URLs in Markdown are resolved against the document's folder:

- `<img src="img/a.png">` → `/raw/guides/img/a.png`
- a link to another library document → `#/doc/<path>` (opens in the app)
- a link to any other library file → `/raw/<path>` in a new tab
- `#anchor` links are left alone; the app scrolls to them

In EPUB content, links between the book's internal files are reduced to their
`#fragment`; images are already inline `data:` URIs.

## Why HTML documents are framed

An HTML document brings its own CSS and JavaScript. In a sandboxed iframe
(without `allow-same-origin`) it renders as its author intended but runs in an
opaque origin, so it cannot read or alter the app. `/raw/*.html` responses also
carry a `Content-Security-Policy: sandbox …` header, so the same holds when the
file is opened directly.
