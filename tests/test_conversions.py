"""Tests for the conversion cache."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from sleepydocs.conversions import ConversionCache, ConversionError
from sleepydocs.library import Library


def testEpubIsCachedUntilTheSourceChanges(libraryDir: Path, tmp_path: Path) -> None:
    """A conversion is reused; editing the source yields a new key and prune drops the old."""

    library = Library(libraryDir)
    library.scan()
    cache = ConversionCache(library, tmp_path / "cache")

    first = cache.epubFor(library.get("notes/todo.txt"))
    assert cache.epubFor(library.get("notes/todo.txt")) == first

    source = libraryDir / "notes" / "todo.txt"
    source.write_text("buy oat milk\n", encoding="utf-8")
    os.utime(source, ns=(1, 1))
    library.scan()
    second = cache.epubFor(library.get("notes/todo.txt"))

    assert second != first
    assert cache.prune() == 1
    assert not first.exists() and second.exists()


def testEpubOriginalsAreServedAsIs(libraryDir: Path, tmp_path: Path) -> None:
    """EPUB documents are never converted."""

    (libraryDir / "book.epub").write_bytes(b"PK")
    library = Library(libraryDir)
    library.scan()
    cache = ConversionCache(library, tmp_path / "cache")

    assert cache.epubFor(library.get("book.epub")) == libraryDir / "book.epub"


def testFailuresAreRememberedAndReported(libraryDir: Path, tmp_path: Path) -> None:
    """A broken document raises, is listed in status, and is not retried."""

    (libraryDir / "broken.pdf").write_bytes(b"not a pdf")
    library = Library(libraryDir)
    library.scan()
    cache = ConversionCache(library, tmp_path / "cache")
    broken = library.get("broken.pdf")

    with pytest.raises(ConversionError):
        cache.epubFor(broken)
    with pytest.raises(ConversionError):
        cache.epubFor(broken)
    assert len(cache.status()["failures"]) == 1
    assert not list((tmp_path / "cache" / "epub").iterdir())
