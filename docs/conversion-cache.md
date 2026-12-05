# Conversion cache

`sleepydocs/conversions.py` turns documents into EPUB (for e-readers) and turns
EPUBs into HTML (for the web app). Conversion itself is done by
[sleepyconvert](sleepyconvert.md).

## Layout

```txt
/cache/epub/<key>.epub   # EPUB of a md/txt/html/pdf document
/cache/html/<key>.html   # single-page HTML of an epub document
```

EPUB documents are served as-is and never converted to EPUB.

## Keys

```txt
key = sha256(path, size, mtime_ns, sleepyconvert version)[:32]
```

Editing, replacing or renaming a file changes its key, so a stale output is
never served. Upgrading sleepyconvert changes every key, so everything is
re-converted with the new code.

## Producing an entry

`ConversionCache._convert`:

1. takes a per-key lock (two Kobos asking at once trigger one conversion);
2. returns the file if it already exists;
3. converts into `.<key>.<pid>.partial.<ext>`, then atomically renames it into
   place, so a half-written file is never served;
4. on failure, records the error under the key and raises `ConversionError`
   (HTTP 500 with the message). The document is not retried until it changes.
   Failures are listed at `/api/status`.

## Pre-warm

After each scan that changed something, `prewarm()` queues every document
without an EPUB onto a single background thread. Kobo downloads are then
instant. Disable with `SLEEPYDOCS_PREWARM=false` to convert only on demand.

## Pruning

After each scan that changed something, `prune()` deletes cache files whose key
matches no current document, and forgets failures for documents that are gone.

The cache is disposable: deleting it only costs re-conversion time.
