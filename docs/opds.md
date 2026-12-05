# OPDS catalog

[OPDS](https://specs.opds.io/opds-1.2) is the Atom-based catalog format e-reader
apps use to browse and download books. SleepyDocs serves OPDS 1.2 from
`sleepydocs/routes/opds.py` with templates in `templates/opds/`.

## Feeds

| URL                      | Contents                                         |
| ------------------------ | ------------------------------------------------ |
| `/opds`                  | Root: Browse folders, All documents, Recent      |
| `/opds/browse/<folder>`  | One folder: subfolders, then documents           |
| `/opds/all`              | Every document, A–Z by path                      |
| `/opds/recent`           | 50 most recently modified                        |
| `/opds/search?q=<terms>` | Path search (same rules as the web app)          |
| `/opds/opensearch.xml`   | OpenSearch description pointing at the search    |

Lists are paged 50 entries at a time with `rel="next"`/`rel="previous"` links.

## Entries

- Folders are entries with a `subsection` link, titled `name/`.
- Documents are titled with the file name and extension (`setup.md`); the
  `author` field holds the folder, so readers show where the file lives.
- Every document has an acquisition link to `/epub/<path>`
  (`application/epub+zip`). PDFs also offer the original (`application/pdf`),
  which KOReader renders well and keeps the layout.

All links are absolute, built from the request's host, so the catalog works
under whatever address the Kobo used. Behind a reverse proxy, make sure it
forwards `Host` / `X-Forwarded-*` headers (uvicorn trusts them).
