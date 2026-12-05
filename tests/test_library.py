"""Tests for the document index."""

from __future__ import annotations

from pathlib import Path

from sleepydocs.library import Library


def testScanIndexesSupportedVisibleFiles(libraryDir: Path) -> None:
    """Only supported, non-hidden files are indexed, with POSIX relative paths."""

    library = Library(libraryDir)

    assert library.scan() is True
    assert [document.path for document in library.documents()] == [
        "guides/setup.md",
        "notes/todo.txt",
        "page.html",
    ]
    assert library.version == 1


def testRescanOnlyBumpsVersionOnChange(libraryDir: Path) -> None:
    """An unchanged tree keeps the version; an added file bumps it."""

    library = Library(libraryDir)
    library.scan()

    assert library.scan() is False
    assert library.version == 1

    (libraryDir / "new.pdf").write_bytes(b"%PDF-1.4")
    assert library.scan() is True
    assert library.version == 2
    assert library.get("new.pdf").kind == "pdf"


def testSearchMatchesAllTermsInPath(libraryDir: Path) -> None:
    """Search terms are case-insensitive and must all appear in the path."""

    library = Library(libraryDir)
    library.scan()

    assert [d.path for d in library.search("GUIDES setup")] == ["guides/setup.md"]
    assert library.search("guides todo") == []
    assert len(library.search("")) == 3


def testListFolder(libraryDir: Path) -> None:
    """Folders list immediate subfolders and documents."""

    library = Library(libraryDir)
    library.scan()

    folders, documents = library.listFolder("")
    assert folders == ["guides", "notes"]
    assert [d.name for d in documents] == ["page.html"]
    assert library.listFolder("guides")[1][0].stem == "setup"


def testResolveFileRefusesEscapes(libraryDir: Path) -> None:
    """Raw file access stays inside the root and skips hidden paths."""

    library = Library(libraryDir)
    (libraryDir.parent / "outside.txt").write_text("secret", encoding="utf-8")

    assert library.resolveFile("guides/img/logo.png") is not None
    assert library.resolveFile("../outside.txt") is None
    assert library.resolveFile("guides/../../outside.txt") is None
    assert library.resolveFile(".hidden/secret.md") is None
    assert library.resolveFile("guides") is None
