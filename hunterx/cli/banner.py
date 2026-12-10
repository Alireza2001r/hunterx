from __future__ import annotations

from rich.text import Text

from hunterx.cli.console import console
from hunterx.core.application import HunterX

_LOGO = (
    "██╗  ██╗██╗   ██╗███╗   ██╗████████╗███████╗██████╗ ██╗  ██╗",
    "██║  ██║██║   ██║████╗  ██║╚══██╔══╝██╔════╝██╔══██╗╚██╗██╔╝",
    "███████║██║   ██║██╔██╗ ██║   ██║   █████╗  ██████╔╝ ╚███╔╝ ",
    "██╔══██║██║   ██║██║╚██╗██║   ██║   ██╔══╝  ██╔══██╗ ██╔██╗ ",
    "██║  ██║╚██████╔╝██║ ╚████║   ██║   ███████╗██║  ██║██╔╝ ██╗",
    "╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝",
)

_GRADIENT = ("#8FBCBB", "#88C0D0", "#81A1C1", "#5E81AC", "#8F8FBF", "#B48EAD")


def print_banner() -> None:

    console.print()

    if console.width >= len(_LOGO[0]) + 2:

        for line, color in zip(_LOGO, _GRADIENT):

            console.print(Text(f" {line}", style=f"bold {color}"))

    else:

        console.print(Text(" HUNTERX", style="bold #88C0D0"))

    console.print(
        f" [title]Reconnaissance Framework[/title]  "
        f"[success]v{HunterX.VERSION}[/success]"
    )