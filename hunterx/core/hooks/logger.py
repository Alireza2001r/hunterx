from __future__ import annotations

from hunterx.cli.console import console
from hunterx.cli.panels import scan_configuration, section
from hunterx.core.hooks.base import Hook
from hunterx.core.logger import logger


class LoggerHook(Hook):

    def before_scan(
        self,
        context,
    ) -> None:

        self._index = 0

        logger.blank()

        scan_configuration(
            context,
        )

    def after_scan(
        self,
        context,
    ) -> None:

        pass

    def before_plugin(
        self,
        context,
        plugin,
    ) -> None:

        self._index += 1

        section(
            f"{self._index}/{len(context.selected_plugins)}  "
            f"{plugin.name.upper()}"
        )

    def after_plugin(
        self,
        context,
        plugin,
    ) -> None:

        elapsed = (
            context.metrics.metrics.plugins.get(
                plugin.name,
                0.0,
            )
        )

        console.print(
            f"\n  [success]✓ {plugin.name}[/success] "
            f"[subtitle]done in {elapsed:.2f}s[/subtitle]"
        )