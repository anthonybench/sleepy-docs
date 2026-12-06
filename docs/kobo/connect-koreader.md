# Connecting KOReader to SleepyDocs

Do this once per Kobo. The Kobo and the server must be on the same network.

## Add the catalog

1. In KOReader, turn on Wi-Fi: top menu → **gear** tab (Settings) → **Network** →
   **Wi-Fi connection**. KOReader also offers to turn it on when you open a catalog.
2. Top menu → **🔍 Search** → **OPDS catalog**.
3. Tap **+** (add catalog) and enter:
   - **Name:** `SleepyDocs`
   - **URL:** `http://<server>:8734/opds` (e.g. `http://192.168.1.20:8734/opds`)
4. Save. No username or password.

The URL must end in `/opds`. The bare address is the web app, and KOReader silently does
nothing with it.

Using an IP address avoids `.local` name resolution problems on the Kobo. Give
the server a fixed IP (a DHCP reservation in your router) so the URL never
changes.

## Use it

- **Browse folders** mirrors the library tree.
- **All documents** is everything A–Z; **Recently changed** is newest first.
- **Search** matches file and folder names: all words must appear in the path.
- Tap a document and choose a format: **EPUB** (every document) or **Original
  PDF** (PDFs only; usually better for layout-heavy PDFs).
- KOReader asks for a download folder the first time; pick something like
  `/mnt/onboard/SleepyDocs`.

## Updates

OPDS is browse-and-download: a document you have downloaded does not update
itself when the file on the server changes. Download it again, or check
**Recently changed**.
