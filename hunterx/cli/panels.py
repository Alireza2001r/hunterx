from __future__ import annotations

from rich import box
from rich.markup import escape
from rich.padding import Padding
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table

from hunterx.cli.console import console


def section(
    title: str,
) -> None:

    console.print(
        Padding(
            Rule(
                f"[bold white on #5E81AC] {title} [/]",
                style="#5E81AC",
                align="left",
                characters="━",
            ),
            (1, 2, 1, 2),
        )
    )


def scan_configuration(
    context,
) -> None:

    table = Table(show_header=False, box=None, pad_edge=False, padding=(0, 2))

    table.add_column(style="key", no_wrap=True)
    table.add_column(style="value", overflow="fold")

    http = context.config.http

    rows = [
        ("Target", f"[target]{escape(context.target)}[/target]"),
        ("Modules", ", ".join(p.name for p in context.selected_plugins)),
        ("Method", context.method),
        ("Threads", str(context.config.scanner.workers)),
        ("Rate limit", f"{http.rate_limit:g} req/s" if http.rate_limit else "off"),
        ("Proxy", escape(http.proxy) if http.proxy else "off"),
        ("Headers", escape(", ".join(context.custom_headers)) or "default"),
        ("Workspace", escape(f"./.hunterx/{context.target}")),
    ]

    for key, value in rows:

        table.add_row(key, value)

    console.print(
        Panel.fit(
            table,
            title="[header]Scan Configuration[/header]",
            border_style="border",
            padding=(0, 2),
        )
    )


def scan_summary(
    context,
) -> None:

    section("SUMMARY")

    table = Table(
        box=box.SIMPLE_HEAD,
        header_style="header",
        border_style="border",
        show_footer=True,
    )

    table.add_column("Module", footer="Total", style="plugin")
    table.add_column(
        "Time",
        footer=f"{context.metrics.elapsed:.2f}s",
        justify="right",
    )

    for name, elapsed in context.metrics.metrics.plugins.items():

        table.add_row(name, f"{elapsed:.2f}s")

    console.print(table)

    console.print(
        f"  [success]✓ Scan completed[/success]  "
        f"[subtitle]results in ./.hunterx/{escape(context.target)}[/subtitle]\n"
    )