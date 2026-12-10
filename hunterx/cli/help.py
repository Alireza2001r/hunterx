"""
Help screens: banner, Typer's option tables, then grouped examples.
"""

from __future__ import annotations

from rich.markup import escape
from rich.panel import Panel
from rich.text import Text
from typer.core import TyperCommand, TyperGroup

from hunterx.cli.banner import print_banner
from hunterx.cli.catalog import MAIN_EXAMPLES, SCAN_EXAMPLES
from hunterx.cli.console import console


def print_examples(groups: dict[str, list[tuple[str, str]]]) -> None:

    body = Text()

    for index, (section, examples) in enumerate(groups.items()):

        if index:
            body.append("\n")

        body.append(f"{section}\n", style="header")

        for description, command in examples:

            body.append(f"  # {description}\n", style="subtitle")
            body.append(f"  {command}\n", style="info")

    body.rstrip()

    console.print(
        Panel(
            body,
            title="Examples",
            title_align="left",
            border_style="border",
        )
    )


class MainHelp(TyperGroup):

    def format_help(self, ctx, formatter) -> None:

        print_banner()

        super().format_help(ctx, formatter)

        print_examples(MAIN_EXAMPLES)

        console.print(
            f" [warning]{escape('Scan only targets you are authorized to test.')}[/warning]\n"
        )


class ScanHelp(TyperCommand):

    def format_help(self, ctx, formatter) -> None:

        print_banner()

        super().format_help(ctx, formatter)

        print_examples(SCAN_EXAMPLES)