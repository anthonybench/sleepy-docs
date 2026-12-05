"""OPDS 1.2 catalog for e-reader apps (KOReader on Kobo, and others).

Feeds:

- ``/opds``                 root navigation feed
- ``/opds/browse/<folder>`` one folder: subfolders + documents, mirroring the tree
- ``/opds/all``             every document, flat
- ``/opds/recent``          most recently modified documents
- ``/opds/search?q=…``      path search (OpenSearch description at
  ``/opds/opensearch.xml``)

Every document offers an EPUB acquisition link; PDFs also offer the original.
"""

from __future__ import annotations

import time
from urllib.parse import quote, urlencode

from fastapi import APIRouter, Query, Request
from fastapi.responses import Response

from sleepydocs.library import Document
from sleepydocs.routes.common import getLibrary, humanSize, isoTime

router = APIRouter(prefix="/opds")

PAGE_SIZE = 50
RECENT_COUNT = 50
NAVIGATION_TYPE = "application/atom+xml;profile=opds-catalog;kind=navigation"
ACQUISITION_TYPE = "application/atom+xml;profile=opds-catalog;kind=acquisition"


def _feedResponse(request: Request, template: str, context: dict[str, object]) -> Response:
    """Render an OPDS template as an Atom XML response.

    Parameters:
        request: The current request.
        template: Template file name under ``templates/opds``.
        context: Template variables (``base``, ``title`` and ``now`` are added).

    Returns:
        The XML response.
    """

    base = str(request.base_url).rstrip("/")
    full_context = {
        "base": base,
        "catalog_title": request.app.state.settings.title,
        "now": isoTime(time.time()),
        "navigation_type": NAVIGATION_TYPE,
        "acquisition_type": ACQUISITION_TYPE,
        "quote": quote,
        "isoTime": isoTime,
        "humanSize": humanSize,
        **context,
    }
    media_type = (
        "application/opensearchdescription+xml"
        if template == "opensearch.xml"
        else "application/atom+xml; charset=utf-8"
    )
    return request.app.state.templates.TemplateResponse(
        request, f"opds/{template}", full_context, media_type=media_type
    )


def _paginate(
    request: Request, documents: list[Document], page: int, params: dict[str, str]
) -> dict[str, object]:
    """Slice a document list into one page and build next/previous links.

    Parameters:
        request: The current request.
        documents: All matching documents.
        page: The 1-based page number.
        params: Extra query parameters to keep in page links (e.g. ``q``).

    Returns:
        Template variables ``documents``, ``next_url`` and ``previous_url``.
    """

    start = (page - 1) * PAGE_SIZE
    base = str(request.base_url).rstrip("/") + request.url.path

    def pageUrl(number: int) -> str:
        return f"{base}?{urlencode({**params, 'page': number})}"

    return {
        "documents": documents[start : start + PAGE_SIZE],
        "next_url": pageUrl(page + 1) if start + PAGE_SIZE < len(documents) else None,
        "previous_url": pageUrl(page - 1) if page > 1 else None,
    }


@router.get("")
@router.get("/")
def root(request: Request) -> Response:
    """Root navigation feed.

    Parameters:
        request: The current request.

    Returns:
        The feed.
    """

    return _feedResponse(request, "root.xml", {"count": len(getLibrary(request).documents())})


@router.get("/opensearch.xml")
def openSearch(request: Request) -> Response:
    """OpenSearch description pointing at the search feed.

    Parameters:
        request: The current request.

    Returns:
        The description document.
    """

    return _feedResponse(request, "opensearch.xml", {})


@router.get("/browse")
@router.get("/browse/{folder:path}")
def browse(request: Request, folder: str = "", page: int = Query(1, ge=1)) -> Response:
    """One folder of the library tree.

    Parameters:
        request: The current request.
        folder: The folder path relative to the library root.
        page: The 1-based page of documents.

    Returns:
        The feed.
    """

    folder = folder.strip("/")
    subfolders, documents = getLibrary(request).listFolder(folder)
    parent = folder.rsplit("/", 1)[0] if "/" in folder else ""
    context = {
        "feed_id": f"browse:{folder}",
        "title": folder.rsplit("/", 1)[-1] if folder else "Browse",
        "folder": folder,
        "parent_url": (f"/opds/browse/{quote(parent)}" if folder else "/opds"),
        "subfolders": subfolders if page == 1 else [],
        **_paginate(request, documents, page, {}),
    }
    return _feedResponse(request, "documents.xml", context)


@router.get("/all")
def allDocuments(request: Request, page: int = Query(1, ge=1)) -> Response:
    """Every document, flat and sorted by path.

    Parameters:
        request: The current request.
        page: The 1-based page.

    Returns:
        The feed.
    """

    context = {
        "feed_id": "all",
        "title": "All documents",
        "parent_url": "/opds",
        **_paginate(request, getLibrary(request).documents(), page, {}),
    }
    return _feedResponse(request, "documents.xml", context)


@router.get("/recent")
def recentDocuments(request: Request) -> Response:
    """The most recently modified documents, newest first.

    Parameters:
        request: The current request.

    Returns:
        The feed.
    """

    newest = sorted(getLibrary(request).documents(), key=lambda d: d.mtime_ns, reverse=True)
    context = {
        "feed_id": "recent",
        "title": "Recently changed",
        "parent_url": "/opds",
        "documents": newest[:RECENT_COUNT],
    }
    return _feedResponse(request, "documents.xml", context)


@router.get("/search")
def search(request: Request, q: str = "", page: int = Query(1, ge=1)) -> Response:
    """Documents whose path contains every search term.

    Parameters:
        request: The current request.
        q: The search text.
        page: The 1-based page.

    Returns:
        The feed.
    """

    context = {
        "feed_id": f"search:{q}",
        "title": f"Search: {q}",
        "parent_url": "/opds",
        **_paginate(request, getLibrary(request).search(q), page, {"q": q}),
    }
    return _feedResponse(request, "documents.xml", context)
