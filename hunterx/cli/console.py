from rich.console import Console
from rich.padding import Padding
from rich.panel import Panel
from rich.table import Table

from hunterx.cli.theme import hunterx_theme


class HunterXConsole(Console):
    """
    Indents every table and fitted panel to line up with log lines.
    """

    def print(self, *objects, **kwargs) -> None:

        objects = tuple(
            Padding(item, (1, 0, 0, 2), expand=False)
            if isinstance(item, Table)
            or (isinstance(item, Panel) and not item.expand)
            else item
            for item in objects
        )

        super().print(*objects, **kwargs)


console = HunterXConsole(
    theme=hunterx_theme,
)