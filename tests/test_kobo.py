"""Tests for the stock-Kobo-browser HTML page."""

from __future__ import annotations

from fastapi.testclient import TestClient


def testKoboBrowseAndSearch(client: TestClient) -> None:
    """The page lists folders and EPUB download links, and searches."""

    page = client.get("/kobo").text
    assert 'href="/kobo/browse/guides"' in page
    assert 'href="/epub/page.html"' in page
    assert "<script" not in page

    results = client.get("/kobo/search?q=setup").text
    assert 'href="/epub/guides/setup.md"' in results
    assert "No documents match." in client.get("/kobo/search?q=zzz").text
