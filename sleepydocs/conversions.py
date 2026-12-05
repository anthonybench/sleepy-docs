"""Converted-file cache: EPUBs for e-readers and HTML for EPUBs shown on the web.

Conversions are done by ``sleepyconvert`` and stored under the cache folder as
``<cache>/<format>/<key>.<format>``. The key hashes the document's path, size and
mtime, so editing or replacing a file automatically produces a new key and the
stale output is pruned on the next scan.
"""

from __future__ import annotations

import hashlib
import logging
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from sleepyconvert.api import convertFile

from sleepydocs.library import Document, Library

logger = logging.getLogger(__name__)


def _converterVersion() -> str:
    """Return the installed sleepyconvert version, part of every cache key.

    Upgrading sleepyconvert therefore re-converts everything with the new code.

    Returns:
        The version string, or ``"unknown"``.
    """

    try:
        return version("sleepyconvert")
    except PackageNotFoundError:
        return "unknown"


class ConversionError(RuntimeError):
    """Raised when a document cannot be converted."""


class ConversionCache:
    """Converts documents on demand, caching results on disk.

    Each output is produced at most once at a time (per-key locks), written to a
    temporary file and atomically renamed into place, so readers never see a
    partial file. Failures are remembered per key so a broken document is not
    retried until it changes.
    """

    def __init__(self, library: Library, cache_dir: Path) -> None:
        """Create a cache rooted at ``cache_dir``.

        Parameters:
            library: The document index.
            cache_dir: The writable cache folder.

        Returns:
            None.
        """

        self.library = library
        self.cache_dir = cache_dir
        self.failures: dict[str, str] = {}
        self._converter_version = _converterVersion()
        self._locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()
        self._prewarm_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="prewarm")
        self._pending: set[str] = set()
        for output_format in ("epub", "html"):
            (cache_dir / output_format).mkdir(parents=True, exist_ok=True)

    def cacheKey(self, document: Document) -> str:
        """Return the cache key of a document's current contents.

        Parameters:
            document: The document.

        Returns:
            A hex digest of path, size, mtime and converter version.
        """

        material = (
            f"{document.path}\0{document.size}\0{document.mtime_ns}\0{self._converter_version}"
        )
        return hashlib.sha256(material.encode("utf-8")).hexdigest()[:32]

    def _lockFor(self, key: str) -> threading.Lock:
        """Return the lock serializing work on one cache entry.

        Parameters:
            key: The cache entry key (format-qualified).

        Returns:
            The lock.
        """

        with self._locks_guard:
            return self._locks.setdefault(key, threading.Lock())

    def _convert(self, document: Document, output_format: str) -> Path:
        """Return the cached conversion of a document, converting if needed.

        Parameters:
            document: The source document.
            output_format: ``epub`` or ``html``.

        Returns:
            The path of the converted file.

        Raises:
            ConversionError: When conversion fails (now or previously).
        """

        key = self.cacheKey(document)
        entry = f"{output_format}/{key}"
        target = self.cache_dir / output_format / f"{key}.{output_format}"
        with self._lockFor(entry):
            if target.is_file():
                return target
            if entry in self.failures:
                raise ConversionError(self.failures[entry])
            partial = target.with_name(f".{key}.{os.getpid()}.partial.{output_format}")
            try:
                convertFile(self.library.documentPath(document), partial)
                os.replace(partial, target)
            except Exception as error:
                partial.unlink(missing_ok=True)
                message = f"Could not convert {document.path} to {output_format}: {error}"
                self.failures[entry] = message
                logger.warning(message)
                raise ConversionError(message) from error
            logger.info("Converted %s -> %s", document.path, output_format)
            return target

    def epubFor(self, document: Document) -> Path:
        """Return an EPUB for a document (the original when it already is one).

        Parameters:
            document: The source document.

        Returns:
            The EPUB file path.
        """

        if document.kind == "epub":
            return self.library.documentPath(document)
        return self._convert(document, "epub")

    def htmlForEpub(self, document: Document) -> Path:
        """Return a single-page HTML rendering of an EPUB document.

        Parameters:
            document: An EPUB document.

        Returns:
            The HTML file path.
        """

        return self._convert(document, "html")

    def isEpubReady(self, document: Document) -> bool:
        """Report whether a document's EPUB is available without converting.

        Parameters:
            document: The document.

        Returns:
            ``True`` for EPUB originals and already-converted documents.
        """

        if document.kind == "epub":
            return True
        return (self.cache_dir / "epub" / f"{self.cacheKey(document)}.epub").is_file()

    def prewarm(self) -> None:
        """Queue background EPUB conversion of every document not yet converted.

        Returns:
            None.
        """

        for document in self.library.documents():
            key = self.cacheKey(document)
            if self.isEpubReady(document) or f"epub/{key}" in self.failures:
                continue
            if key in self._pending:
                continue
            self._pending.add(key)
            self._prewarm_pool.submit(self._prewarmOne, document, key)

    def _prewarmOne(self, document: Document, key: str) -> None:
        """Convert one document in the background, swallowing failures.

        Parameters:
            document: The document.
            key: Its cache key.

        Returns:
            None.
        """

        try:
            if self.library.get(document.path) == document:
                self.epubFor(document)
        except ConversionError:
            pass
        finally:
            self._pending.discard(key)

    def prune(self) -> int:
        """Delete cached files that no longer match any current document.

        Returns:
            The number of files deleted.
        """

        live_keys = {self.cacheKey(document) for document in self.library.documents()}
        removed = 0
        for output_format in ("epub", "html"):
            for cached in (self.cache_dir / output_format).iterdir():
                key = cached.name.lstrip(".").split(".", 1)[0]
                if key not in live_keys:
                    cached.unlink(missing_ok=True)
                    removed += 1
        self.failures = {
            entry: message
            for entry, message in self.failures.items()
            if entry.split("/", 1)[1] in live_keys
        }
        return removed

    def status(self) -> dict[str, int | list[str]]:
        """Summarize the cache for the status endpoint.

        Returns:
            Counts of documents, ready EPUBs and pending work, plus failures.
        """

        documents = self.library.documents()
        return {
            "documents": len(documents),
            "epub_ready": sum(1 for document in documents if self.isEpubReady(document)),
            "pending": len(self._pending),
            "failures": sorted(self.failures.values()),
        }

    def shutdown(self) -> None:
        """Stop the background pool without waiting for queued work.

        Returns:
            None.
        """

        self._prewarm_pool.shutdown(wait=False, cancel_futures=True)
