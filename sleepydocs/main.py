"""Process entry point: ``sleepydocs`` (console script) or ``python -m sleepydocs.main``."""

from __future__ import annotations

import logging

import uvicorn

from sleepydocs.app import createApp
from sleepydocs.config import loadSettings


def run() -> None:
    """Load settings from the environment and serve the app with uvicorn.

    Returns:
        None.
    """

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    settings = loadSettings()
    uvicorn.run(
        createApp(settings),
        host=settings.host,
        port=settings.port,
        proxy_headers=True,
        forwarded_allow_ips="*",
    )


if __name__ == "__main__":
    run()
