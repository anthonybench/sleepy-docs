# sleepyconvert

All format conversion is done by
[sleepyconvert](https://github.com/anthonybench/convert) (PyPI:
`sleepyconvert`), a separate project by the same author. SleepyDocs needs
version **2.4.0+**, which added `txt` and `epub` to the document category and a
library API.

## What SleepyDocs calls

```python
from sleepyconvert.api import convertFile

convertFile("/library/guides/setup.md", "/cache/epub/<key>.epub")
convertFile("/library/books/novel.epub", "/cache/html/<key>.html")
```

`sleepyconvert.api.convertFile` infers the conversion from the extensions and,
unlike the CLI, never touches `~/sleepyconfig`, never prints, and never archives
outputs.

## What the EPUBs look like

Documented in sleepyconvert's own `docs/epub.md`. In short: chapters split at
top-level headings, a table of contents (EPUB 3 nav plus EPUB 2 NCX for older
Kobo firmware), local images embedded, scripts and styles stripped, PDFs reduced
to reflowed text.

## Building against an unreleased sleepyconvert

```sh
./tools/vendor_convert.sh ../convert   # builds vendor/sleepyconvert-*.whl
docker compose build                   # the Dockerfile installs vendor/*.whl first
```

For local development, install the checkout in editable mode instead:

```sh
uv pip install -e ../convert
```
