"""Runtime settings, read once from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _envBool(name: str, default: bool) -> bool:
    """Read a boolean environment variable.

    Parameters:
        name: The variable name.
        default: The value when unset.

    Returns:
        ``True`` for ``1/true/yes/on`` (any case), ``False`` for anything else.
    """

    raw_value = os.getenv(name)
    if raw_value is None:
        return default
    return raw_value.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    """SleepyDocs settings. Every field maps to a ``SLEEPYDOCS_*`` variable.

    Parameters:
        library_dir: The watched documentation folder (read-only is fine).
        cache_dir: Writable folder for converted EPUBs and rendered HTML.
        host: Interface to bind.
        port: Port to bind.
        title: Name shown in the web app, OPDS catalog and Kobo page.
        prewarm: Convert every document to EPUB in the background after scans.
        force_polling: Poll for file changes instead of using inotify (needed
            for network shares such as SMB/NFS).
        rescan_seconds: Interval of the safety-net full rescan.
    """

    library_dir: Path
    cache_dir: Path
    host: str = "0.0.0.0"
    port: int = 8734
    title: str = "SleepyDocs"
    prewarm: bool = True
    force_polling: bool = False
    rescan_seconds: int = 300


def loadSettings() -> Settings:
    """Build settings from the environment.

    Returns:
        The populated settings.
    """

    return Settings(
        library_dir=Path(os.getenv("SLEEPYDOCS_LIBRARY", "/library")).expanduser().resolve(),
        cache_dir=Path(os.getenv("SLEEPYDOCS_CACHE", "/cache")).expanduser().resolve(),
        host=os.getenv("SLEEPYDOCS_HOST", "0.0.0.0"),
        port=int(os.getenv("SLEEPYDOCS_PORT", "8734")),
        title=os.getenv("SLEEPYDOCS_TITLE", "SleepyDocs"),
        prewarm=_envBool("SLEEPYDOCS_PREWARM", True),
        force_polling=_envBool("SLEEPYDOCS_FORCE_POLLING", False),
        rescan_seconds=int(os.getenv("SLEEPYDOCS_RESCAN_SECONDS", "300")),
    )
