"""Tests for the web app API and file routes."""

from __future__ import annotations

import zipfile
from io import BytesIO

from fastapi.testclient import TestClient


def testIndexAndHealth(client: TestClient) -> None:
    """The app shell and health probe are served."""

    assert "SleepyDocs" in client.get("/").text
    assert client.get("/api/health").json() == {"status": "ok"}
    assert client.get("/static/app.js").status_code == 200


def testLibraryListing(client: TestClient) -> None:
    """The library endpoint lists documents with kinds."""

    payload = client.get("/api/library").json()

    assert payload["version"] == 1
    assert {d["path"]: d["kind"] for d in payload["documents"]} == {
        "guides/setup.md": "md",
        "notes/todo.txt": "txt",
        "page.html": "html",
    }


def testMarkdownRendersSafelyWithRewrittenLinks(client: TestClient) -> None:
    """Markdown is highlighted, sanitized, and its relative URLs rewritten."""

    payload = client.get("/api/document/guides/setup.md").json()
    html = payload["html"]

    assert payload["mode"] == "html" and payload["name"] == "setup.md"
    assert 'href="#/doc/notes/todo.txt"' in html
    assert 'src="/raw/guides/img/logo.png"' in html
    assert 'class="highlight"' in html
    assert "<script" not in html and "onclick" not in html and "javascript:" not in html


def testTextAndFrameModes(client: TestClient) -> None:
    """Text documents return text; HTML documents are framed from /raw."""

    assert client.get("/api/document/notes/todo.txt").json()["text"] == "buy milk\n"
    page = client.get("/api/document/page.html").json()
    assert page["mode"] == "frame" and page["src"] == "/raw/page.html"


def testRawServesFilesWithSandboxForHtml(client: TestClient) -> None:
    """Raw files are served inline; HTML carries a sandbox CSP; escapes 404."""

    page = client.get("/raw/page.html")
    assert page.headers["content-security-policy"].startswith("sandbox")
    assert client.get("/raw/guides/setup.md").headers["content-type"].startswith("text/plain")
    assert client.get("/raw/guides/img/logo.png").status_code == 200
    assert client.get("/raw/..%2F..%2Fetc/passwd").status_code == 404
    assert client.get("/raw/.hidden/secret.md").status_code == 404


def testEpubDownloadConvertsAndCaches(client: TestClient) -> None:
    """EPUB downloads are valid zips, named after the file, and cached."""

    response = client.get("/epub/guides/setup.md")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/epub+zip"
    assert 'filename="setup.epub"' in response.headers["content-disposition"]
    with zipfile.ZipFile(BytesIO(response.content)) as archive:
        assert archive.read("mimetype") == b"application/epub+zip"
    assert client.get("/api/status").json()["epub_ready"] == 1


def testMissingDocument404(client: TestClient) -> None:
    """Unknown documents are 404 everywhere."""

    assert client.get("/api/document/nope.md").status_code == 404
    assert client.get("/epub/nope.md").status_code == 404
