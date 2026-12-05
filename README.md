<div align="center">

<img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/logo.svg" alt="SleepyDocs logo" width="96" height="96">

# SleepyDocs

### Drop it in a folder. Read it anywhere.

A self-hosted documentation library for the homelab. Put Markdown, EPUB, PDF, text and HTML in one
folder, in any structure you like, and read them in a beautiful web app or on every Kobo in the
house.

[![License: AGPL-3.0-only](https://img.shields.io/badge/license-AGPL--3.0--only-cba6f7?style=flat-square&labelColor=1e1e2e)][license]
[![Docker](https://img.shields.io/badge/docker-ready-89b4fa?style=flat-square&logo=docker&logoColor=89b4fa&labelColor=1e1e2e)][dockerhub]
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-f9e2af?style=flat-square&logo=python&logoColor=f9e2af&labelColor=1e1e2e)][github]
[![OPDS 1.2](https://img.shields.io/badge/OPDS-1.2-a6e3a1?style=flat-square&labelColor=1e1e2e)][docs-opds]
[![Kobo + KOReader](https://img.shields.io/badge/Kobo-KOReader-fab387?style=flat-square&labelColor=1e1e2e)][docs-kobo]
[![Catppuccin Mocha](https://img.shields.io/badge/theme-Catppuccin%20Mocha-f5c2e7?style=flat-square&labelColor=1e1e2e)](https://catppuccin.com)

**[Quick start](#-quick-start)** · **[Features](#-features)** · **[Kobo setup](#-on-your-kobo)** ·
**[Configuration](#%EF%B8%8F-configuration)** · **[Docs][docs]**

<br>

![SleepyDocs rendering a Markdown runbook with a table, an admonition and highlighted code][shot-markdown]

</div>

## 🌙 Why

Documentation ends up everywhere: runbooks in Markdown, appliance manuals as PDFs, saved web pages,
a few EPUBs, notes in `.txt`. SleepyDocs gives all of it **one home and one interface**, without a
database, an import step or an account. The folder *is* the library: copy a file in and it's there
seconds later, in the browser and on your e-readers.

## ✨ Features

|     |                                                                                                                                                      |
| --- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| 🪄  | **Magic folder.** Add, edit, move or delete files and every screen updates within seconds. No import, no rescan button.                              |
| 🎨  | **Beautiful web app.** Catppuccin Mocha, a file tree, instant search, keyboard navigation, and the file name with its extension always in view.      |
| 📄  | **Every format, rendered natively.** Highlighted Markdown, sandboxed HTML, the browser's own PDF viewer, readable EPUBs and plain text.                |
| 📚  | **Built for Kobo.** An OPDS catalog that mirrors your folders, with search, for KOReader. A no-JavaScript page covers the stock browser.             |
| 🔁  | **Everything becomes EPUB.** Markdown, HTML, text and PDF convert to clean, e-ink-friendly EPUBs with chapters, a table of contents and images.     |
| ⚡  | **Pre-converted and cached.** Conversion runs in the background, so downloads on the Kobo are instant. The cache is disposable.                     |
| 🔒  | **Read-only and offline.** Your folder is mounted read-only, and nothing is loaded from the internet: no CDN, no telemetry, no account.             |
| 🐳  | **One container.** A single small Python service. No database, no front-end build, nothing else to run.                                            |

## 📸 Screenshots

<table>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/web-welcome.png" alt="Welcome screen with document counts and recent changes"></td>
    <td width="50%"><img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/web-epub.png" alt="An EPUB rendered in the web app"></td>
  </tr>
  <tr>
    <td align="center"><b>Home</b>: what's in the library and what changed</td>
    <td align="center"><b>EPUB</b>: books read right in the browser</td>
  </tr>
  <tr>
    <td width="50%"><img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/web-html.png" alt="A saved HTML manual rendered with its own styles"></td>
    <td width="50%"><img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/web-text.png" alt="A plain-text file"></td>
  </tr>
  <tr>
    <td align="center"><b>HTML</b>: saved pages keep their own look, safely sandboxed</td>
    <td align="center"><b>Text</b>: spacing and line breaks preserved</td>
  </tr>
</table>

<p align="center">
  <img src="https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/kobo-page.png" alt="The Kobo page showing search results" width="360"><br>
  <b>Kobo</b>: big tap targets, high contrast and short pages, built for e-ink
</p>

## 📄 Supported formats

| Format   | Extensions             | In the browser                                 | On the Kobo                           |
| -------- | ---------------------- | ---------------------------------------------- | ------------------------------------- |
| Markdown | `.md` `.markdown`      | Rendered, with syntax highlighting and tables  | EPUB, split into chapters at headings |
| HTML     | `.html` `.htm`         | Its own styles and scripts, in a sandbox       | EPUB, cleaned for e-ink               |
| PDF      | `.pdf`                 | The browser's built-in PDF viewer              | EPUB (text) **or** the original PDF   |
| EPUB     | `.epub`                | Rendered as one scrolling page                 | The original EPUB                     |
| Text     | `.txt`                 | Monospace, line breaks preserved               | EPUB                                  |

Conversions are done by [sleepyconvert][sleepyconvert], a small format-conversion CLI and library
from the same author.

## 🚀 Quick start

### Docker

```sh
docker run -d --name sleepydocs \
  -p 8734:8734 \
  -v /path/to/your/docs:/library:ro \
  -v sleepydocs-cache:/cache \
  --restart unless-stopped \
  anthonybench/sleepydocs:latest
```

### Docker Compose

```yaml
services:
  sleepydocs:
    image: anthonybench/sleepydocs:latest
    container_name: sleepydocs
    restart: unless-stopped
    ports:
      - "8734:8734"
    volumes:
      - /path/to/your/docs:/library:ro # the magic folder
      - sleepydocs-cache:/cache        # converted EPUBs; safe to delete

volumes:
  sleepydocs-cache:
```

### From source

```sh
git clone https://github.com/anthonybench/sleepydocs.git && cd sleepydocs
mkdir library                  # put your documents here
docker compose up -d --build
```

### Then open

| Where                  | Address                     |
| ---------------------- | --------------------------- |
| 🖥️ Any browser          | `http://<server>:8734`      |
| 📖 Kobo with KOReader   | `http://<server>:8734/opds` |
| 📱 Kobo stock browser   | `http://<server>:8734/kobo` |

## 📖 On your Kobo

SleepyDocs recommends **[KOReader][koreader]**. It runs alongside the stock Kobo software, so nothing
is erased and you can switch back at any time. It also has a built-in OPDS client and excellent
PDF support.

1. **[Why KOReader?][docs-why]** The options compared.
2. **[Install KOReader][docs-install]** takes about ten minutes per device, with a one-click
   installer or by hand.
3. **[Add the catalog][docs-connect]**: in KOReader, go to *Search → OPDS catalog → +* and enter
   `http://<server>:8734/opds`.

Then browse your folders, search, and tap to download. PDFs offer both an EPUB and the original.

No KOReader? Open `http://<server>:8734/kobo` in the [stock Kobo browser][docs-stock] and tap a
document to download it straight into *My Books*.

## ⚙️ Configuration

Everything is an environment variable, and every one has a sensible default.

| Variable                    | Default      | What it does                                                         |
| --------------------------- | ------------ | -------------------------------------------------------------------- |
| `SLEEPYDOCS_TITLE`          | `SleepyDocs` | Name shown in the web app, the catalog and on the Kobo               |
| `SLEEPYDOCS_PREWARM`        | `true`       | Convert everything to EPUB in the background for instant downloads   |
| `SLEEPYDOCS_FORCE_POLLING`  | `false`      | Poll for changes. Turn on when the server mounts the folder over NFS/SMB |
| `SLEEPYDOCS_RESCAN_SECONDS` | `300`        | Interval of the safety-net full rescan                               |
| `SLEEPYDOCS_PORT`           | `8734`       | Port inside the container                                            |
| `SLEEPYDOCS_LIBRARY`        | `/library`   | Folder to serve (read-only is fine)                                  |
| `SLEEPYDOCS_CACHE`          | `/cache`     | Writable folder for converted files                                  |

## 🧭 How it works

```text
   your folder (read-only)                         cache volume
           │                                            ▲
   watcher ┴─► index ──── new or changed files ───► converter ──► sleepyconvert
           │                                            │          (→ EPUB)
           ▼                                            ▼
   ┌─────────────────────┬──────────────────────┬──────────────────────┐
   │ Web app  /          │ OPDS catalog  /opds  │ Kobo page  /kobo     │
   └─────────────────────┴──────────────────────┴──────────────────────┘
        browsers               KOReader               stock browser
```

- A **file watcher** (plus a periodic rescan as a safety net) keeps an in-memory index of the folder.
  There's no database: the folder is the source of truth.
- Each new or changed file is **converted to EPUB in the background** and cached under a key
  derived from the file's path, size and modification time, so stale copies are never served.
- The **web app** asks the server for each document already rendered, and polls for library changes
  every few seconds.

The full story, written for humans, is in **[docs/][docs]**.

## 💡 Good to know

<details>
<summary><b>My documents live on a NAS share</b></summary>

If the server mounts the folder over NFS or SMB, file-change events from other machines never
arrive. Set `SLEEPYDOCS_FORCE_POLLING=true`. A folder on the server's own disk doesn't need this,
even if you share it out to other machines.

</details>

<details>
<summary><b>Permissions</b></summary>

The container runs as UID/GID `1000`. It only needs to **read** your folder, and to **write** to
the cache.

</details>

<details>
<summary><b>Can I put it on the internet?</b></summary>

SleepyDocs has no login. It's designed for a trusted home network. To reach it from outside, put
it behind a reverse proxy with authentication, or use a VPN such as WireGuard or Tailscale.

</details>

<details>
<summary><b>Do downloaded documents update on the Kobo?</b></summary>

OPDS is browse-and-download, so a copy on the Kobo stays as it was. New and changed files appear
in the catalog immediately (see *Recently changed*). Download them again to update.

</details>

<details>
<summary><b>How do I reset the cache?</b></summary>

`docker compose down -v` (or delete the `sleepydocs-cache` volume). It's rebuilt on demand, and
your library is never touched.

</details>

## 🛠️ Development

```sh
uv venv && uv pip install -e ".[dev]"
./tools/dev.sh       # http://localhost:8734, serving examples/library
./tools/test.sh      # pytest
./tools/format.sh    # shfmt, black, prettier
```

Start with [docs/architecture.md][docs-architecture]. Every part of the system has its own short
doc.

## 🙏 Built with

[FastAPI](https://fastapi.tiangolo.com) · [watchfiles](https://github.com/samuelcolvin/watchfiles) ·
[Python-Markdown](https://python-markdown.github.io) · [Pygments](https://pygments.org) ·
[sleepyconvert][sleepyconvert] · [Catppuccin](https://catppuccin.com) · and it pairs with
[KOReader][koreader]

## 📜 License

[GNU Affero General Public License v3.0 only][license]. You're free to use, study, change and share
SleepyDocs. If you run a modified version as a network service, you must offer its source code to
the people using it.

<!-- Links: absolute so they also work on Docker Hub and in blog reposts. -->

[github]: https://github.com/anthonybench/sleepydocs
[dockerhub]: https://hub.docker.com/r/anthonybench/sleepydocs
[license]: https://github.com/anthonybench/sleepydocs/blob/main/LICENSE
[docs]: https://github.com/anthonybench/sleepydocs/blob/main/docs/README.md
[docs-architecture]: https://github.com/anthonybench/sleepydocs/blob/main/docs/architecture.md
[docs-opds]: https://github.com/anthonybench/sleepydocs/blob/main/docs/opds.md
[docs-kobo]: https://github.com/anthonybench/sleepydocs/blob/main/docs/kobo/why-koreader.md
[docs-why]: https://github.com/anthonybench/sleepydocs/blob/main/docs/kobo/why-koreader.md
[docs-install]: https://github.com/anthonybench/sleepydocs/blob/main/docs/kobo/install-koreader.md
[docs-connect]: https://github.com/anthonybench/sleepydocs/blob/main/docs/kobo/connect-koreader.md
[docs-stock]: https://github.com/anthonybench/sleepydocs/blob/main/docs/kobo/stock-browser.md
[shot-markdown]: https://raw.githubusercontent.com/anthonybench/sleepydocs/main/docs/assets/web-markdown.png
[sleepyconvert]: https://github.com/anthonybench/convert
[koreader]: https://koreader.rocks
