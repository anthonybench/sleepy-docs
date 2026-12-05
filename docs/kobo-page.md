# Kobo page

`/kobo` (`sleepydocs/routes/kobo.py`, template `templates/kobo/list.html`) is a
plain HTML version of the library for the Kobo's built-in browser, for devices
without KOReader.

- No JavaScript; black on white; large tap targets.
- 20 documents per page, because scrolling on e-ink is slow.
- Folders link to `/kobo/browse/<folder>`; the search form goes to
  `/kobo/search?q=`.
- Tapping a document downloads `/epub/<path>`, which stock Kobo firmware adds to
  the library. PDFs also link the original.

Use guide: [kobo/stock-browser.md](kobo/stock-browser.md).
