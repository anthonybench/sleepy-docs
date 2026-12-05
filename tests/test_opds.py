"""Tests for the OPDS catalog."""

from __future__ import annotations

from xml.etree import ElementTree

from fastapi.testclient import TestClient

ATOM = "{http://www.w3.org/2005/Atom}"


def _feed(client: TestClient, url: str) -> ElementTree.Element:
    """Fetch and parse an Atom feed, asserting it is well-formed.

    Parameters:
        client: The test client.
        url: The feed URL.

    Returns:
        The feed root element.
    """

    response = client.get(url)
    assert response.status_code == 200
    assert "xml" in response.headers["content-type"]
    return ElementTree.fromstring(response.content)


def testRootFeedLinksToSections(client: TestClient) -> None:
    """The root feed is navigation with browse/all/recent and search links."""

    feed = _feed(client, "/opds")
    hrefs = [link.get("href") for link in feed.iter(f"{ATOM}link")]

    assert any(href.endswith("/opds/browse") for href in hrefs)
    assert any(href.endswith("/opds/all") for href in hrefs)
    assert any(href.endswith("/opds/opensearch.xml") for href in hrefs)


def testBrowseMirrorsFolders(client: TestClient) -> None:
    """Browsing lists subfolders and documents with EPUB acquisition links."""

    feed = _feed(client, "/opds/browse")
    titles = [entry.findtext(f"{ATOM}title") for entry in feed.iter(f"{ATOM}entry")]
    assert titles == ["guides/", "notes/", "page.html"]

    guides = _feed(client, "/opds/browse/guides")
    entry = next(guides.iter(f"{ATOM}entry"))
    acquisition = [
        link.get("href")
        for link in entry.iter(f"{ATOM}link")
        if link.get("rel") == "http://opds-spec.org/acquisition"
    ]
    assert acquisition == ["http://testserver/epub/guides/setup.md"]


def testSearchAndOpenSearch(client: TestClient) -> None:
    """Search returns matching entries; the OpenSearch template points at it."""

    feed = _feed(client, "/opds/search?q=todo")
    assert [e.findtext(f"{ATOM}title") for e in feed.iter(f"{ATOM}entry")] == ["todo.txt"]

    description = client.get("/opds/opensearch.xml").text
    assert "/opds/search?q={searchTerms}" in description
