"""Helpers shared by the route modules."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException, Request
from fastapi.responses import FileResponse

from sleepydocs.conversions import ConversionCache, ConversionError
from sleepydocs.library import Document, Library


def getLibrary(request: Request) -> Library:
    """Return the application's document index.

    Parameters:
        request: The current request.

    Returns:
        The library.
    """

    return request.app.state.library


def getCache(request: Request) -> ConversionCache:
    """Return the application's conversion cache.

    Parameters:
        request: The current request.

    Returns:
        The cache.
    """

    return request.app.state.cache


def requireDocument(request: Request, path: str) -> Document:
    """Look up a document or fail with 404.

    Parameters:
        request: The current request.
        path: The document path relative to the library root.

    Returns:
        The document.
    """

    document = getLibrary(request).get(path)
    if document is None:
        raise HTTPException(status_code=404, detail=f"No such document: {path}")
    return document


def epubResponse(request: Request, document: Document) -> FileResponse:
    """Serve a document as an EPUB download, converting it if necessary.

    Parameters:
        request: The current request.
        document: The document.

    Returns:
        The file response.
    """

    try:
        epub_path: Path = getCache(request).epubFor(document)
    except ConversionError as error:
        raise HTTPException(status_code=500, detail=str(error)) from error
    return FileResponse(
        epub_path, media_type="application/epub+zip", filename=f"{document.stem}.epub"
    )


def isoTime(timestamp: float) -> str:
    """Format a POSIX timestamp as RFC 3339 UTC (as Atom requires).

    Parameters:
        timestamp: Seconds since the epoch.

    Returns:
        The formatted time.
    """

    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def humanSize(size: int) -> str:
    """Format a byte count for people.

    Parameters:
        size: Size in bytes.

    Returns:
        E.g. ``"12 KB"``.
    """

    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"
