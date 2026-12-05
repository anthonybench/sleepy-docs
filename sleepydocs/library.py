"""The in-memory index of documents in the library folder."""

from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

# File suffix -> document kind. Anything else in the library is ignored.
DOCUMENT_KINDS: dict[str, str] = {
    ".md": "md",
    ".markdown": "md",
    ".txt": "txt",
    ".html": "html",
    ".htm": "html",
    ".pdf": "pdf",
    ".epub": "epub",
}


@dataclass(frozen=True)
class Document:
    """One document in the library.

    Parameters:
        path: Path relative to the library root, POSIX style (``a/b/c.md``).
        kind: One of the values of ``DOCUMENT_KINDS``.
        size: Size in bytes.
        mtime_ns: Last-modified time in nanoseconds.
    """

    path: str
    kind: str
    size: int
    mtime_ns: int

    @property
    def name(self) -> str:
        """The file name with extension, e.g. ``guide.md``."""

        return PurePosixPath(self.path).name

    @property
    def stem(self) -> str:
        """The file name without extension, e.g. ``guide``."""

        return PurePosixPath(self.path).stem

    @property
    def folder(self) -> str:
        """The containing folder relative to the root (``""`` for the root)."""

        parent = str(PurePosixPath(self.path).parent)
        return "" if parent == "." else parent

    @property
    def mtime(self) -> float:
        """Last-modified time in seconds since the epoch."""

        return self.mtime_ns / 1e9


def matchesQuery(document: Document, query: str) -> bool:
    """Report whether every whitespace-separated term occurs in the document path.

    Parameters:
        document: The document to test.
        query: The search text; case-insensitive.

    Returns:
        ``True`` when all terms match (an empty query matches everything).
    """

    haystack = document.path.lower()
    return all(term in haystack for term in query.lower().split())


class Library:
    """Thread-safe index of the documents under a root folder.

    The index is rebuilt wholesale by ``scan``; readers always see a complete
    snapshot. ``version`` increments whenever a scan changes the index, which
    clients use to notice updates cheaply.
    """

    def __init__(self, root: Path) -> None:
        """Create an empty index for ``root``.

        Parameters:
            root: The library folder.

        Returns:
            None.
        """

        self.root = root.resolve()
        self.version = 0
        self._documents: dict[str, Document] = {}
        self._lock = threading.Lock()

    def scan(self) -> bool:
        """Walk the root folder and rebuild the index.

        Hidden files and folders (names starting with ``.``) are skipped.

        Returns:
            ``True`` when the set of documents or any size/mtime changed.
        """

        found: dict[str, Document] = {}
        for directory, folder_names, file_names in os.walk(self.root):
            folder_names[:] = sorted(name for name in folder_names if not name.startswith("."))
            for file_name in file_names:
                kind = DOCUMENT_KINDS.get(Path(file_name).suffix.lower())
                if kind is None or file_name.startswith("."):
                    continue
                full_path = Path(directory) / file_name
                try:
                    stat = full_path.stat()
                except OSError:
                    continue
                relative = full_path.relative_to(self.root).as_posix()
                found[relative] = Document(relative, kind, stat.st_size, stat.st_mtime_ns)

        with self._lock:
            changed = found != self._documents
            if changed:
                self._documents = found
                self.version += 1
        return changed

    def documents(self) -> list[Document]:
        """Return every document, sorted by path (case-insensitive).

        Returns:
            The documents.
        """

        with self._lock:
            snapshot = list(self._documents.values())
        return sorted(snapshot, key=lambda document: document.path.lower())

    def get(self, path: str) -> Document | None:
        """Look up a document by its relative path.

        Parameters:
            path: The POSIX path relative to the root.

        Returns:
            The document, or ``None`` when it is not indexed.
        """

        with self._lock:
            return self._documents.get(path.strip("/"))

    def search(self, query: str) -> list[Document]:
        """Return documents whose path contains every term of ``query``.

        Parameters:
            query: The search text.

        Returns:
            The matching documents, sorted by path.
        """

        return [document for document in self.documents() if matchesQuery(document, query)]

    def listFolder(self, folder: str) -> tuple[list[str], list[Document]]:
        """List the immediate subfolders and documents of a folder.

        Only folders that (transitively) contain documents are listed.

        Parameters:
            folder: The folder path relative to the root (``""`` for the root).

        Returns:
            ``(subfolder_names, documents)``, both sorted case-insensitively.
        """

        prefix = f"{folder.strip('/')}/" if folder.strip("/") else ""
        subfolders: set[str] = set()
        documents: list[Document] = []
        for document in self.documents():
            if not document.path.startswith(prefix):
                continue
            remainder = document.path[len(prefix) :]
            if "/" in remainder:
                subfolders.add(remainder.split("/", 1)[0])
            else:
                documents.append(document)
        return sorted(subfolders, key=str.lower), documents

    def documentPath(self, document: Document) -> Path:
        """Return the absolute path of an indexed document.

        Parameters:
            document: The document.

        Returns:
            The absolute file path.
        """

        return self.root / document.path

    def resolveFile(self, path: str) -> Path | None:
        """Resolve a relative path to a file inside the root, refusing escapes.

        Used for raw file access (documents and the images they reference).

        Parameters:
            path: The POSIX path relative to the root.

        Returns:
            The absolute file path, or ``None`` when it is outside the root,
            hidden, or not a file.
        """

        relative = PurePosixPath(path.strip("/"))
        if any(part.startswith(".") for part in relative.parts):
            return None
        candidate = (self.root / relative).resolve()
        if not candidate.is_relative_to(self.root) or not candidate.is_file():
            return None
        return candidate
