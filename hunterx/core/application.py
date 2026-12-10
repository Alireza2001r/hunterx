"""
HunterX Application Core
"""

from __future__ import annotations

from hunterx.core.config import Config
from hunterx.core.logger import logger
from hunterx.core.result import ScanResult
from hunterx.core.scanner import ScanEngine
from hunterx.core.workspace.manager import WorkspaceManager


class HunterX:
    """
    Main HunterX application.
    """

    VERSION = "0.3.1"

    def __init__(self) -> None:

        self.config = Config()

        self.result = ScanResult()

        self.workspace = WorkspaceManager()

        self.initialized = False

    def initialize(self) -> None:
        self.initialized = True



    def run(
        self,
        target: str,
        plugins: list[str] | None = None,
        custom_headers: dict[str, str] | None = None,
        method: str = "GET",
        depth: int | None = None,
        wordlist: str | None = None,
        fresh: bool = False,
    ) -> None:

        if not self.initialized:

            self.initialize()

        if fresh:

            logger.info(
                "Cleaning workspace..."
            )

            self.workspace.clear(
                target,
            )

            logger.success(
                "Workspace cleaned."
            )

        #
        # New scan result
        #

        self.result = ScanResult()

        #
        # Runtime config
        #

        if depth is not None:

            self.config.crawler.depth = depth

        if wordlist is not None:

            self.config.directory.wordlist = wordlist

        #
        # Scan engine
        #

        engine = ScanEngine(
            config=self.config,
            result=self.result,
        )

        engine.run(
            target=target,
            plugins=plugins,
            custom_headers=custom_headers,
            method=method,
        )