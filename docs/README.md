# Developer documentation

Short, single-topic notes on how SleepyDocs works. Start with
[architecture.md](architecture.md).

## How it works

- [architecture.md](architecture.md) — the parts and how a file flows through them
- [library-index.md](library-index.md) — scanning the folder, search, safe paths
- [watching.md](watching.md) — noticing new, changed and deleted files
- [conversion-cache.md](conversion-cache.md) — EPUB conversion, caching, failures
- [sleepyconvert.md](sleepyconvert.md) — the conversion library and how it is pinned
- [web-rendering.md](web-rendering.md) — how each format is shown in the browser
- [web-app.md](web-app.md) — the single-page front end
- [opds.md](opds.md) — the e-reader catalog
- [kobo-page.md](kobo-page.md) — the plain HTML page for the stock Kobo browser
- [http-api.md](http-api.md) — every endpoint

## Running it

- [configuration.md](configuration.md) — environment variables
- [deployment.md](deployment.md) — Docker, volumes, permissions, network shares
- [development.md](development.md) — local setup, tests, tools

## Kobo

- [kobo/add-a-kobo.md](kobo/add-a-kobo.md) — start here: the checklist for each new Kobo
- [kobo/why-koreader.md](kobo/why-koreader.md) — which reading software, and why
- [kobo/install-koreader.md](kobo/install-koreader.md) — moving off stock reading software
- [kobo/connect-koreader.md](kobo/connect-koreader.md) — adding the catalog in KOReader
- [kobo/stock-browser.md](kobo/stock-browser.md) — using the stock Kobo browser instead
