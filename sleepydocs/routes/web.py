"""The web app shell, its JSON API, and raw/EPUB file downloads."""

from __future__ import annotations

import mimetypes

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, Response

from sleepydocs.app_paths import STATIC_DIR
from sleepydocs.conversions import ConversionError
from sleepydocs.render import RenderedDocument, renderDocument
from sleepydocs.routes.common import epubResponse, getCache, getLibrary, requireDocument

router = APIRouter()

# Library files are served with these types regardless of the platform's
# mimetypes table, so Markdown and text always display as UTF-8 text.
_TEXT_TYPES = {
    ".md": "text/plain; charset=utf-8",
    ".markdown": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
}

# Raw HTML runs in an opaque origin even when opened directly, so a document's
# scripts can never act as the app.
_HTML_SANDBOX = "sandbox allow-scripts allow-popups allow-popups-to-escape-sandbox"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def index() -> HTMLResponse:
    """Serve the single-page web app.

    Returns:
        The app shell.
    """

    return HTMLResponse((STATIC_DIR / "index.html").read_text(encoding="utf-8"))


@router.get("/api/health")
def health() -> dict[str, str]:
    """Liveness probe for Docker's health check.

    Returns:
        ``{"status": "ok"}``.
    """

    return {"status": "ok"}


@router.get("/api/library")
def library(request: Request) -> dict[str, object]:
    """List every document for the web app's file tree.

    Parameters:
        request: The current request.

    Returns:
        The title, index version and documents.
    """

    documents = getLibrary(request).documents()
    return {
        "title": request.app.state.settings.title,
        "version": getLibrary(request).version,
        "documents": [
            {"path": document.path, "kind": document.kind, "size": document.size,
             "mtime": document.mtime}
            for document in documents
        ],
    }  # fmt: skip


@router.get("/api/version")
def libraryVersion(request: Request) -> dict[str, int]:
    """Return the index version, which changes whenever the library changes.

    Parameters:
        request: The current request.

    Returns:
        ``{"version": n}``.
    """

    return {"version": getLibrary(request).version}


@router.get("/api/status")
def status(request: Request) -> dict[str, object]:
    """Report conversion progress and failures.

    Parameters:
        request: The current request.

    Returns:
        The cache status.
    """

    return {"version": getLibrary(request).version, **getCache(request).status()}


@router.get("/api/document/{path:path}")
def document(request: Request, path: str) -> RenderedDocument:
    """Render one document for display.

    Parameters:
        request: The current request.
        path: The document path relative to the library root.

    Returns:
        The display payload.
    """

    found = requireDocument(request, path)
    try:
        return renderDocument(found, getLibrary(request), getCache(request))
    except ConversionError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    except OSError as error:
        raise HTTPException(status_code=404, detail=f"Could not read {path}") from error


@router.get("/raw/{path:path}")
def raw(request: Request, path: str) -> Response:
    """Serve any file inside the library as-is (documents and their images).

    Parameters:
        request: The current request.
        path: The file path relative to the library root.

    Returns:
        The file response.
    """

    file_path = getLibrary(request).resolveFile(path)
    if file_path is None:
        raise HTTPException(status_code=404, detail=f"No such file: {path}")
    suffix = file_path.suffix.lower()
    media_type = _TEXT_TYPES.get(suffix) or mimetypes.guess_type(file_path.name)[0]
    headers = {"Content-Security-Policy": _HTML_SANDBOX} if suffix in (".html", ".htm") else {}
    return FileResponse(
        file_path,
        media_type=media_type or "application/octet-stream",
        headers=headers,
        content_disposition_type="inline",
    )


@router.get("/epub/{path:path}")
def epub(request: Request, path: str) -> FileResponse:
    """Download a document as EPUB (converted on demand and cached).

    Parameters:
        request: The current request.
        path: The document path relative to the library root.

    Returns:
        The EPUB file response.
    """

    return epubResponse(request, requireDocument(request, path))
