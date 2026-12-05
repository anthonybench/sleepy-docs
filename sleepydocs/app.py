"""FastAPI application factory and the background library watcher."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from watchfiles import awatch

from sleepydocs.app_paths import STATIC_DIR, TEMPLATES_DIR
from sleepydocs.config import Settings
from sleepydocs.conversions import ConversionCache
from sleepydocs.library import Library
from sleepydocs.routes import kobo, opds, web

logger = logging.getLogger(__name__)


async def refreshLibrary(app: FastAPI) -> None:
    """Rescan the library; on change, prune stale cache entries and pre-warm.

    Parameters:
        app: The application whose state holds the library and cache.

    Returns:
        None.
    """

    library: Library = app.state.library
    cache: ConversionCache = app.state.cache
    if await asyncio.to_thread(library.scan):
        removed = await asyncio.to_thread(cache.prune)
        logger.info(
            "Library changed: %d documents, %d stale cache files removed",
            len(library.documents()),
            removed,
        )
        if app.state.settings.prewarm:
            cache.prewarm()


async def _watchForChanges(app: FastAPI) -> None:
    """Rescan whenever the file system reports a change under the library.

    Parameters:
        app: The application.

    Returns:
        None.
    """

    settings: Settings = app.state.settings
    async for _changes in awatch(
        settings.library_dir, force_polling=settings.force_polling, debounce=1000
    ):
        await refreshLibrary(app)


async def _rescanPeriodically(app: FastAPI) -> None:
    """Safety net: rescan on a fixed interval in case change events are missed.

    Parameters:
        app: The application.

    Returns:
        None.
    """

    while True:
        await asyncio.sleep(app.state.settings.rescan_seconds)
        await refreshLibrary(app)


def createApp(settings: Settings, watch: bool = True) -> FastAPI:
    """Build the application.

    Parameters:
        settings: Runtime settings.
        watch: Start the file watcher and periodic rescan (disabled in tests).

    Returns:
        The FastAPI application.
    """

    if not settings.library_dir.is_dir():
        raise SystemExit(f"Library folder does not exist: {settings.library_dir}")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        await refreshLibrary(app)
        tasks = []
        if watch:
            tasks = [
                asyncio.create_task(_watchForChanges(app)),
                asyncio.create_task(_rescanPeriodically(app)),
            ]
        try:
            yield
        finally:
            for task in tasks:
                task.cancel()
            app.state.cache.shutdown()

    app = FastAPI(title=settings.title, lifespan=lifespan, docs_url=None, redoc_url=None)
    app.state.settings = settings
    app.state.library = Library(settings.library_dir)
    app.state.cache = ConversionCache(app.state.library, settings.cache_dir)
    app.state.templates = Jinja2Templates(directory=TEMPLATES_DIR)

    app.include_router(opds.router)
    app.include_router(kobo.router)
    app.include_router(web.router)
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
    return app
