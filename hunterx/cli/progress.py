from __future__ import annotations

from rich.progress import Progress, SpinnerColumn, TextColumn

from hunterx.cli.console import console

progress = Progress(
    SpinnerColumn(),
    TextColumn("[plugin]{task.description}"),
    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    console=console,
    transient=True,
)