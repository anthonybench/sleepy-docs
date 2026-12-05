"""Turn library documents into payloads the web app can display.

Each document renders in one of three modes:

- ``html``: an HTML fragment injected into the page (Markdown, EPUB);
- ``text``: plain text shown in a ``<pre>`` (txt);
- ``frame``: the raw file shown in an iframe (PDF via the browser's viewer, HTML
  in a sandbox so its own styles and scripts cannot touch the app).
"""

from __future__ import annotations

import posixpath
from typing import TypedDict
from urllib.parse import quote, unquote, urlsplit

from bs4 import BeautifulSoup
from markdown import markdown

from sleepydocs.conversions import ConversionCache
from sleepydocs.library import Document, Library

WEB_MARKDOWN_EXTENSIONS = ["extra", "sane_lists", "toc", "admonition", "codehilite"]
WEB_MARKDOWN_CONFIG = {"codehilite": {"css_class": "highlight", "guess_lang": False}}
_UNSAFE_TAGS = ("script", "style", "object", "embed", "iframe", "frame", "base", "meta", "link")


class RenderedDocument(TypedDict, total=False):
    """JSON payload describing how to display a document.

    Parameters:
        path: Path relative to the library root.
        name: File name with extension.
        folder: Containing folder relative to the root.
        kind: Document kind (md, txt, html, pdf, epub).
        size: Size in bytes.
        mtime: Last-modified time, seconds since the epoch.
        mode: ``html``, ``text`` or ``frame``.
        html: The HTML fragment (``html`` mode).
        text: The plain text (``text`` mode).
        src: The iframe URL (``frame`` mode).
    """

    path: str
    name: str
    folder: str
    kind: str
    size: int
    mtime: float
    mode: str
    html: str
    text: str
    src: str


def rawUrl(path: str) -> str:
    """Return the URL serving a library file as-is.

    Parameters:
        path: Path relative to the library root.

    Returns:
        The URL path.
    """

    return f"/raw/{quote(path)}"


def renderDocument(
    document: Document, library: Library, cache: ConversionCache
) -> RenderedDocument:
    """Render a document for the web app.

    Parameters:
        document: The document to render.
        library: The document index (for reading files and resolving links).
        cache: The conversion cache (for EPUB -> HTML).

    Returns:
        The display payload.
    """

    payload = RenderedDocument(
        path=document.path,
        name=document.name,
        folder=document.folder,
        kind=document.kind,
        size=document.size,
        mtime=document.mtime,
    )
    source_path = library.documentPath(document)

    match document.kind:
        case "md":
            source_text = source_path.read_text(encoding="utf-8-sig", errors="replace")
            body_html = markdown(
                source_text,
                extensions=WEB_MARKDOWN_EXTENSIONS,
                extension_configs=WEB_MARKDOWN_CONFIG,
            )
            payload["mode"] = "html"
            payload["html"] = rewriteForWeb(body_html, document.folder, library)
        case "txt":
            payload["mode"] = "text"
            payload["text"] = source_path.read_text(encoding="utf-8-sig", errors="replace")
        case "epub":
            page = cache.htmlForEpub(document).read_text(encoding="utf-8")
            soup = BeautifulSoup(page, "html.parser")
            body = soup.body if soup.body is not None else soup
            payload["mode"] = "html"
            payload["html"] = rewriteForWeb(body.decode_contents(), None, library)
        case _:
            payload["mode"] = "frame"
            payload["src"] = rawUrl(document.path)
    return payload


def rewriteForWeb(body_html: str, folder: str | None, library: Library) -> str:
    """Make an HTML fragment safe to inject and fix up its relative URLs.

    Removes scripts, styles and embedded frames plus ``on*`` handlers and
    ``javascript:`` URLs. When ``folder`` is given, relative image sources are
    pointed at ``/raw/…`` and relative links to other library documents become
    in-app routes (``#/doc/…``). When ``folder`` is ``None`` (EPUB content),
    relative links have no meaning outside the book and are reduced to their
    ``#fragment``.

    Parameters:
        body_html: The fragment to rewrite.
        folder: The document's folder relative to the root, or ``None``.
        library: The document index.

    Returns:
        The rewritten fragment.
    """

    soup = BeautifulSoup(body_html, "html.parser")
    for element in soup.find_all(_UNSAFE_TAGS):
        element.decompose()

    for element in soup.find_all(True):
        for attribute in list(element.attrs):
            value = element.attrs[attribute]
            if attribute.lower().startswith("on") or (
                isinstance(value, str) and value.strip().lower().startswith("javascript:")
            ):
                del element.attrs[attribute]

    for image in soup.find_all("img", src=True):
        resolved = _resolveRelative(image["src"], folder)
        if resolved is not None:
            image["src"] = rawUrl(resolved)
        image["loading"] = "lazy"

    for link in soup.find_all("a", href=True):
        href = link["href"]
        parts = urlsplit(href)
        if parts.scheme or href.startswith(("#", "/")):
            if parts.scheme in ("http", "https"):
                link["target"] = "_blank"
                link["rel"] = "noopener noreferrer"
            continue
        if folder is None:
            if parts.fragment:
                link["href"] = f"#{parts.fragment}"
            else:
                link.unwrap()
            continue
        resolved = _resolveRelative(href, folder)
        if resolved is None:
            continue
        if library.get(resolved) is not None:
            link["href"] = f"#/doc/{quote(resolved)}"
        else:
            link["href"] = rawUrl(resolved)
            link["target"] = "_blank"
    return str(soup)


def _resolveRelative(url: str, folder: str | None) -> str | None:
    """Resolve a relative URL against a document folder.

    Parameters:
        url: The URL as written in the document.
        folder: The document's folder relative to the root, or ``None``.

    Returns:
        The normalized root-relative path, or ``None`` when the URL is absolute,
        a data URI, an anchor, outside the root, or there is no folder.
    """

    parts = urlsplit(url)
    if folder is None or parts.scheme or parts.netloc or not parts.path:
        return None
    if parts.path.startswith("/"):
        return None
    normalized = posixpath.normpath(posixpath.join(folder, unquote(parts.path)))
    if normalized.startswith("../") or normalized in ("..", "."):
        return None
    return normalized
