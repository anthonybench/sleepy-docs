# HTTP API

`<path>` is a document path relative to the library root, URL-encoded per
segment (e.g. `guides/my%20notes.md`).

## Web app

| Method & path              | Returns                                                   |
| -------------------------- | --------------------------------------------------------- |
| `GET /`                    | The web app                                               |
| `GET /api/library`         | `{title, version, documents: [{path, kind, size, mtime}]}`|
| `GET /api/version`         | `{version}`; changes whenever the library changes         |
| `GET /api/document/<path>` | Render payload (see below); 404 unknown, 500 conversion   |
| `GET /api/status`          | `{version, documents, epub_ready, pending, failures}`     |
| `GET /api/health`          | `{status: "ok"}` (Docker health check)                    |

Render payload: `{path, name, folder, kind, size, mtime, mode}` plus `html`
(mode `html`), `text` (mode `text`) or `src` (mode `frame`).

## Files

| Method & path       | Returns                                                         |
| ------------------- | --------------------------------------------------------------- |
| `GET /raw/<path>`   | Any library file as-is, inline. HTML gets a sandbox CSP header. |
| `GET /epub/<path>`  | The document as EPUB, as `<name>.epub` (converted on demand)    |

## E-readers

| Path              | See                        |
| ----------------- | -------------------------- |
| `/opds/…`         | [opds.md](opds.md)         |
| `/kobo/…`         | [kobo-page.md](kobo-page.md) |

There is no authentication: SleepyDocs is meant for a trusted home network. Put
it behind a reverse proxy with auth if it must be reachable elsewhere.
