# Architecture

One Python process (FastAPI on uvicorn) in one container.

```txt
            /library (read-only)                       /cache (writable)
                   │                                         ▲
   watchfiles ──►  Library  ──── documents ────►  ConversionCache ──► sleepyconvert
   + rescan      (library.py)                     (conversions.py)     (EPUB, HTML)
                   │                                         │
                   ▼                                         ▼
   ┌───────────────┬──────────────────────┬─────────────────────────────┐
   │ web.py        │ opds.py              │ kobo.py                     │
   │ /  /api/*     │ /opds/*              │ /kobo/*                     │
   │ /raw/* /epub/*│ (KOReader)           │ (stock Kobo browser)        │
   └───────────────┴──────────────────────┴─────────────────────────────┘
        ▲                  ▲                          ▲
     browsers         Kobo + KOReader          Kobo stock browser
```

## Life of a file

1. You copy `guides/setup.md` into the library folder.
2. The watcher sees a change and calls `refreshLibrary` (`app.py`).
3. `Library.scan` rebuilds the index; the index `version` increments.
4. The cache prunes outputs of deleted/changed files and queues a background
   EPUB conversion of `setup.md` (pre-warm).
5. Browsers polling `/api/version` see the new version and refresh their tree.
6. A browser opens it: `/api/document/guides/setup.md` returns rendered HTML.
7. A Kobo opens it: `/epub/guides/setup.md` returns the cached EPUB (or converts
   it right then if pre-warm has not reached it yet).

## Source map

| File                         | Responsibility                                  |
| ---------------------------- | ----------------------------------------------- |
| `sleepydocs/main.py`         | Entry point: settings → app → uvicorn           |
| `sleepydocs/config.py`       | `SLEEPYDOCS_*` environment variables            |
| `sleepydocs/app.py`          | App factory, watcher and periodic rescan tasks  |
| `sleepydocs/library.py`      | Document index                                  |
| `sleepydocs/conversions.py`  | Converted-file cache                            |
| `sleepydocs/render.py`       | Per-format web rendering                        |
| `sleepydocs/routes/*.py`     | HTTP endpoints                                  |
| `sleepydocs/templates/`      | Jinja templates for OPDS XML and the Kobo page  |
| `sleepydocs/static/`         | The web app (HTML, CSS, JS; no build step)      |

## Design choices

- **No database.** The folder is the source of truth; the index is rebuilt in
  memory from a directory walk, which is fast for tens of thousands of files.
- **No front-end build.** Plain JS and CSS, nothing fetched from a CDN, so it
  works on an offline LAN and can be read and edited directly.
- **The library is never written to.** All derived files go to the cache, which
  can be deleted at any time.
