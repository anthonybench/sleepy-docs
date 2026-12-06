# Adding a Kobo

The checklist for each new Kobo, start to finish: about 15 minutes. Each step links to the
details. The Kobo needs Wi-Fi on the same network as the server.

## Checklist

1. **Set up the Kobo normally.** Sign in or skip sign-in, connect to Wi-Fi, and let it install any
   firmware update. A firmware update that arrives later can undo step 2.
2. **Install KOReader**, by the one-click installer or by hand with NickelMenu:
   [install-koreader.md](install-koreader.md). Erases nothing.
3. **Launch KOReader**: tap the **NickelMenu** icon (bottom right of the home screen), then
   **KOReader**.
4. **Turn on Wi-Fi in KOReader**: tap the top of the screen, open the **gear** tab → **Network**
   → **Wi-Fi connection**, and join your network.
5. **Add the catalog**: **🔍 Search → OPDS catalog → +**, URL `http://<server>:8734/opds` (or
   your reverse-proxy hostname): [connect-koreader.md](connect-koreader.md).
6. **Test**: open the catalog, download one document, and open it.

Not installing KOReader? Bookmark `http://<server>:8734/kobo` in the stock browser instead:
[stock-browser.md](stock-browser.md).

## Afterwards

- **Exit KOReader** from its top menu (☰ → Exit) to get back to the stock software.
- **Firmware updates** can remove NickelMenu (the icon disappears). Copy NickelMenu's
  `KoboRoot.tgz` into `.kobo/` again. KOReader and its catalog are kept.
- **Updating KOReader**: ☰ → Tools/Help → Update, while on Wi-Fi.
- **Downloads don't auto-update**: re-download a document after it changes. **Recently changed**
  in the catalog lists what's new.

## Troubleshooting

| Symptom                                    | Fix                                                                           |
| ------------------------------------------ | ----------------------------------------------------------------------------- |
| Tapping the catalog does nothing           | The URL must end in `/opds`. Without it KOReader gets the web app's page and ignores it. Long-press the catalog → edit. |
| Catalog won't load, but the web app works on a phone | The Kobo may not use your local DNS. Use the server's IP in the URL. |
| Catalog won't load anywhere                | Check the server is running: `curl http://<server>:8734/api/health`.          |
| A document is missing from the catalog    | Hidden files and folders (leading `.`) are skipped. Otherwise wait a few seconds, or see [../watching.md](../watching.md). |
| An EPUB download fails                     | That file couldn't be converted. PDFs offer **Original PDF** as a fallback. Server logs show why. |
| No NickelMenu icon after install           | The Kobo didn't install `KoboRoot.tgz`. Copy it into `.kobo/` again and eject properly. |
