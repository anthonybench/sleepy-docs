"""A plain-HTML library page for the stock Kobo web browser.

No JavaScript, high contrast, big tap targets and short pages (scrolling is slow
on e-ink). Tapping a document downloads its EPUB, which the Kobo adds to its
library. For the best experience use KOReader's OPDS client instead (see
``docs/kobo/``).
"""

from __future__ import annotations

from urllib.parse import quote, urlencode

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse

from sleepydocs.library import Document
from sleepydocs.routes.common import getLibrary, humanSize

router = APIRouter(prefix="/kobo")

PAGE_SIZE = 20


def _render(
    request: Request,
    heading: str,
    documents: list[Document],
    page: int,
    subfolders: list[str] | None = None,
    folder: str = "",
    query: str = "",
) -> HTMLResponse:
    """Render one page of the Kobo listing.

    Parameters:
        request: The current request.
        heading: The page heading.
        documents: All documents to list (paginated here).
        page: The 1-based page number.
        subfolders: Subfolder names to list before documents (first page only).
        folder: The folder being browsed, for building subfolder links.
        query: The search text, kept in the search box and page links.

    Returns:
        The HTML response.
    """

    start = (page - 1) * PAGE_SIZE
    page_params = {"q": query} if query else {}

    def pageUrl(number: int) -> str:
        return f"{request.url.path}?{urlencode({**page_params, 'page': number})}"

    parent = folder.rsplit("/", 1)[0] if "/" in folder else ""
    context = {
        "title": request.app.state.settings.title,
        "heading": heading,
        "query": query,
        "folder": folder,
        "parent_url": (f"/kobo/browse/{quote(parent)}" if parent else "/kobo") if folder else None,
        "subfolders": (
            [
                (name, f"/kobo/browse/{quote(f'{folder}/{name}' if folder else name)}")
                for name in (subfolders or [])
            ]
            if page == 1
            else []
        ),
        "documents": documents[start : start + PAGE_SIZE],
        "total": len(documents),
        "page": page,
        "pages": max(1, -(-len(documents) // PAGE_SIZE)),
        "next_url": pageUrl(page + 1) if start + PAGE_SIZE < len(documents) else None,
        "previous_url": pageUrl(page - 1) if page > 1 else None,
        "quote": quote,
        "humanSize": humanSize,
    }
    return request.app.state.templates.TemplateResponse(request, "kobo/list.html", context)


@router.get("", response_class=HTMLResponse)
@router.get("/", response_class=HTMLResponse)
@router.get("/browse", response_class=HTMLResponse)
@router.get("/browse/{folder:path}", response_class=HTMLResponse)
def browse(request: Request, folder: str = "", page: int = Query(1, ge=1)) -> HTMLResponse:
    """List one folder of the library.

    Parameters:
        request: The current request.
        folder: The folder path relative to the library root.
        page: The 1-based page.

    Returns:
        The HTML page.
    """

    folder = folder.strip("/")
    subfolders, documents = getLibrary(request).listFolder(folder)
    heading = f"/{folder}" if folder else "Library"
    return _render(request, heading, documents, page, subfolders, folder)


@router.get("/search", response_class=HTMLResponse)
def search(request: Request, q: str = "", page: int = Query(1, ge=1)) -> HTMLResponse:
    """List documents whose path contains every search term.

    Parameters:
        request: The current request.
        q: The search text.
        page: The 1-based page.

    Returns:
        The HTML page.
    """

    results = getLibrary(request).search(q) if q.strip() else []
    return _render(request, f"Search: {q}", results, page, query=q)
