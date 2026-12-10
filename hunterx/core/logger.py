"""
HunterX Logger

Centralized logging system for HunterX.
"""

from __future__ import annotations

from hunterx.cli.console import console


class Logger:
    """
    HunterX logger wrapper around Rich Console.
    """

    def __init__(self) -> None:
        self.console = console

    def _write(self, mark: str, message: str) -> None:
        self.console.print(
            f"  {mark} {message}"
        )

    def info(self, message: str) -> None:
        self._write("[border]│[/border]", message)

    def success(self, message: str) -> None:
        self._write("[success]✓[/success]", message)

    def warning(self, message: str) -> None:
        self._write("[warning]▲[/warning]", message)

    def error(self, message: str) -> None:
        self._write("[error]✖[/error]", message)

    def debug(self, message: str) -> None:
        self._write("[plugin]·[/plugin]", message)

    def line(self) -> None:
        self.console.print(
            "  " + "─" * 44,
            style="border",
        )

    def blank(self) -> None:
        self.console.print()


logger = Logger()