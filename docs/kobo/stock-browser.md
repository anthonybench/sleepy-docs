# Using the stock Kobo browser

Without KOReader, the Kobo's built-in web browser can browse SleepyDocs and
download EPUBs straight into the Kobo library.

1. Open the browser. On most firmware it is under **More → Settings → Beta
   features → Web browser**.
2. Go to `http://<server>:8734/kobo` (e.g. `http://192.168.1.20:8734/kobo`) and
   bookmark it.
3. Browse folders or search, then tap a document. The EPUB downloads and appears
   in **My Books**.

The page is plain HTML with no scripts, and 20 items per page, because the stock
browser is slow. The browser's EPUB download support varies by firmware version;
if a download does nothing, use [KOReader](install-koreader.md).
