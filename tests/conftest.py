"""Shared fixtures: a small on-disk library and a test client serving it."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sleepydocs.app import createApp
from sleepydocs.config import Settings


@pytest.fixture
def libraryDir(tmp_path: Path) -> Path:
    """Create a library with one document of each text kind plus noise files.

    Parameters:
        tmp_path: Pytest temporary directory.

    Returns:
        The library folder.
    """

    root = tmp_path / "library"
    (root / "guides" / "img").mkdir(parents=True)
    (root / "notes").mkdir()
    (root / ".hidden").mkdir()
    (root / "guides" / "setup.md").write_text(
        "# Setup\n\nSee [notes](../notes/todo.txt) and ![logo](img/logo.png).\n\n"
        "<script>alert(1)</script><a href='javascript:x()' onclick='y()'>bad</a>\n\n"
        "```python\nprint('hi')\n```\n",
        encoding="utf-8",
    )
    (root / "guides" / "img" / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (root / "notes" / "todo.txt").write_text("buy milk\n", encoding="utf-8")
    (root / "page.html").write_text("<h1>Page</h1><p>Hi</p>", encoding="utf-8")
    (root / "ignored.docx").write_bytes(b"nope")
    (root / ".hidden" / "secret.md").write_text("# no", encoding="utf-8")
    (root / ".dotfile.md").write_text("# no", encoding="utf-8")
    return root


@pytest.fixture
def client(libraryDir: Path, tmp_path: Path) -> Iterator[TestClient]:
    """Serve ``libraryDir`` with the watcher and pre-warming disabled.

    Parameters:
        libraryDir: The library fixture.
        tmp_path: Pytest temporary directory.

    Returns:
        A started test client.
    """

    settings = Settings(library_dir=libraryDir, cache_dir=tmp_path / "cache", prewarm=False)
    with TestClient(createApp(settings, watch=False)) as test_client:
        yield test_client
