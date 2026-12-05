# Library index

`sleepydocs/library.py` keeps an in-memory index of the documents in the
library folder.

## What is indexed

A file is a document when its extension is one of:

| Extension            | Kind   |
| -------------------- | ------ |
| `.md`, `.markdown`   | `md`   |
| `.txt`               | `txt`  |
| `.html`, `.htm`      | `html` |
| `.pdf`               | `pdf`  |
| `.epub`              | `epub` |

Skipped: any file or folder whose name starts with `.`, other extensions, and
symlinked folders (not followed, to avoid loops).

A `Document` is `(path, kind, size, mtime_ns)`. `path` is relative to the root
with `/` separators, e.g. `guides/setup.md`, and is the document's identity in
every URL.

## Scanning

`Library.scan()` walks the whole tree and builds a new dict. If it differs from
the current one (any added/removed path, or any size/mtime change), it is swapped
in under a lock and `version` increments. Readers always see a complete
snapshot. `version` is what browsers poll to notice changes.

## Search

`Library.search(query)` splits the query on whitespace and returns documents
whose path contains every term, case-insensitively. Folder names count, so
`kobo setup` finds `guides/kobo/setup.md`. The web app runs the same rule in the
browser (`search` in `app.js`) and ranks file-name matches first.

## Safe file access

`/raw/<path>` serves any file inside the library (documents and the images they
reference). `Library.resolveFile` refuses paths that contain a hidden part
(including `..`), that resolve outside the root, or that are not files.
