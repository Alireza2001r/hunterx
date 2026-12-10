from __future__ import annotations

from difflib import get_close_matches
from pathlib import Path
from urllib.parse import urlsplit

import typer
from rich.markup import escape
from rich.table import Table

from hunterx.cli.banner import print_banner
from hunterx.cli.catalog import MODULES, NAMES
from hunterx.cli.console import console
from hunterx.cli.help import MainHelp, ScanHelp
from hunterx.core.application import HunterX
from hunterx.core.output.manager import OutputManager
from hunterx.modules.ports.common import parse_ports

_CONTEXT = {"help_option_names": ["-h", "--help"]}

_FORMATS = {".json": "json", ".md": "md"}

app = typer.Typer(
    name="hunterx",
    cls=MainHelp,
    help="[bold cyan]HunterX[/bold cyan] — modular reconnaissance "
    "framework for bug bounty and security research.",
    no_args_is_help=True,
    add_completion=False,
    rich_markup_mode="rich",
    context_settings=_CONTEXT,
)


def _show_version(value: bool) -> None:

    if value:
        print_banner()
        raise typer.Exit()


@app.callback()
def main(
    show_version: bool = typer.Option(
        False,
        "--version",
        "-V",
        callback=_show_version,
        is_eager=True,
        help="Show the version and exit.",
    ),
) -> None:
    pass


def _fail(message: str) -> None:

    console.print(f"\n[error]✗ {escape(message)}[/error]")

    raise typer.Exit(code=1)


def _csv(value: str | None) -> list[str]:

    return [item.strip() for item in (value or "").split(",") if item.strip()]


def _modules_option(value: str | None) -> list[str]:

    names = list(dict.fromkeys(name.lower() for name in _csv(value)))

    for name in names:

        if name not in NAMES:

            close = get_close_matches(name, NAMES, n=1)
            hint = f" Did you mean '{close[0]}'?" if close else " See: hunterx modules"

            _fail(f"Unknown module '{name}'.{hint}")

    return names


def _clean_target(value: str) -> str:
    """
    Accept a pasted URL and reduce it to a bare host. The target is
    also used as a workspace folder name, so it must be safe.
    """

    text = value.strip()

    try:
        parts = urlsplit(text if "://" in text else f"//{text}")
        host, port = parts.hostname, parts.port
    except ValueError:
        host, port = None, None

    if port is not None:
        _fail("Do not put a port in the target. Use -P with the portscanner module.")

    if (
        not host
        or host.startswith(".")
        or ".." in host
        or not all(c.isalnum() or c in ".-_" for c in host)
    ):
        _fail(f"Invalid target: {value}")

    return host


@app.command("help")
def help_command(
    ctx: typer.Context,
    command: str | None = typer.Argument(None, help="Command to explain, e.g. scan"),
) -> None:
    """
    Show help, optionally for one command.
    """

    root = ctx.parent

    if command is None:
        text = root.get_help()

        if text:
            console.print(text)

        return

    target = root.command.get_command(root, command)

    if target is None:
        _fail(f"Unknown command: {command}")

    with target.make_context(command, [], parent=root, resilient_parsing=True) as sub:

        text = sub.get_help()

        if text:
            console.print(text)


@app.command()
def version() -> None:
    """
    Show HunterX version.
    """

    print_banner()
    console.print()


@app.command()
def author() -> None:
    """
    Show HunterX author.
    """

    print_banner()
    console.print("\n[header]Author[/header] : Alireza\n")


@app.command()
def modules() -> None:
    """
    List available modules.
    """

    table = Table(border_style="border", header_style="header")

    table.add_column("Module", style="plugin", no_wrap=True)
    table.add_column("What it does")
    table.add_column("Needs", style="warning")
    table.add_column("Try it (after: hunterx scan example.com)", style="info")

    for name, description, needs, example in MODULES:

        table.add_row(name, description, needs or "-", example)

    print_banner()
    console.print(table)


@app.command(
    cls=ScanHelp,
    no_args_is_help=True,
)
def scan(
    target: str = typer.Argument(
        ...,
        help="Domain, IP or URL. Example: example.com",
    ),
    plugins: str | None = typer.Option(
        None, "--plugins", "-p",
        help="Modules to run, comma separated. Default: all.",
        rich_help_panel="Target & Modules",
    ),
    exclude: str | None = typer.Option(
        None, "--exclude", "-e",
        help="Modules to skip, comma separated.",
        rich_help_panel="Target & Modules",
    ),
    fresh: bool = typer.Option(
        False, "--fresh",
        help="Delete this target's saved results before scanning.",
        rich_help_panel="Target & Modules",
    ),
    output: str | None = typer.Option(
        None, "--output", "-o",
        help="Save a report (.json or .md).",
        rich_help_panel="Output",
    ),
    no_banner: bool = typer.Option(
        False, "--no-banner",
        help="Hide the logo.",
        rich_help_panel="Output",
    ),
    method: str = typer.Option(
        "GET", "--method", "-X",
        help="HTTP method for the http module's request.",
        rich_help_panel="Network",
    ),
    headers: list[str] | None = typer.Option(
        None, "--header", "-H",
        help='Custom header "Key: Value". Repeatable.',
        rich_help_panel="Network",
    ),
    proxy: str | None = typer.Option(
        None, "--proxy",
        help="Proxy URL, e.g. http://127.0.0.1:8080",
        rich_help_panel="Network",
    ),
    insecure: bool = typer.Option(
        False, "--insecure", "-k",
        help="Skip TLS verification (needed for Burp's certificate).",
        rich_help_panel="Network",
    ),
    rate_limit: float | None = typer.Option(
        None, "--rate-limit", min=0.1,
        help="Max HTTP requests per second (shared client only; "
        "not DNS or port scans).",
        rich_help_panel="Network",
    ),
    timeout: float | None = typer.Option(
        None, "--timeout", "-t", min=0.1,
        help="HTTP and DNS timeout in seconds.",
        rich_help_panel="Network",
    ),
    retries: int | None = typer.Option(
        None, "--retries", min=0,
        help="HTTP retries per request.",
        rich_help_panel="Network",
    ),
    threads: int | None = typer.Option(
        None, "--threads", min=1,
        help="Worker threads. Default: 50.",
        rich_help_panel="Network",
    ),
    depth: int = typer.Option(
        2, "--depth", min=0,
        help="Crawl depth.",
        rich_help_panel="Module: crawler",
    ),
    max_pages: int | None = typer.Option(
        None, "--max-pages", min=1,
        help="Page limit. Default: 100.",
        rich_help_panel="Module: crawler",
    ),
    wordlist: str | None = typer.Option(
        None, "--wordlist",
        help="Custom wordlist file.",
        rich_help_panel="Module: directory",
    ),
    extensions: str | None = typer.Option(
        None, "--extensions", "-x",
        help="Extensions to append, e.g. php,txt,bak",
        rich_help_panel="Module: directory",
    ),
    dir_threads: int | None = typer.Option(
        None, "--dir-threads", min=1,
        help="Threads for this module only.",
        rich_help_panel="Module: directory",
    ),
    ports: str | None = typer.Option(
        None, "--ports", "-P",
        help="22 | 22,25 | 1-1000 | - (all ports)",
        rich_help_panel="Module: portscanner",
    ),
    repo: str | None = typer.Option(
        None, "--repo",
        help="GitHub repo as owner/name. Default: auto-discover.",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    commit: str | None = typer.Option(
        None, "--commit",
        help="Commit SHA to analyze.",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    pr: int | None = typer.Option(
        None, "--pr",
        help="Pull request number to analyze.",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    github_token: str | None = typer.Option(
        None, "--github-token", envvar="GITHUB_TOKEN",
        help="GitHub token (higher rate limits).",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    patch_extensions: str | None = typer.Option(
        None, "--patch-extensions",
        help="File types to compare, e.g. py,js,php",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    max_candidates: int = typer.Option(
        25, "--max-candidates", min=1,
        help="Max suggested paths.",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
    similarity_threshold: float = typer.Option(
        0.72, "--similarity-threshold", min=0.0, max=1.0,
        help="Fuzzy-match threshold.",
        rich_help_panel="Module: patch-diff-analyzer",
    ),
) -> None:
    """
    Run a scan against a target you are authorized to test.
    """

    #
    # Validate everything BEFORE scanning
    #

    target = _clean_target(target)

    selected = _modules_option(plugins)
    skipped = _modules_option(exclude)

    if skipped:

        selected = [n for n in (selected or NAMES) if n not in skipped]

        if not selected:
            _fail("--exclude removed every module.")

        for name, _, needs, _ in MODULES:

            if name in selected and needs in skipped:

                console.print(
                    f"[warning]! {name} needs {needs}: it will still run "
                    f"if no saved results exist.[/warning]"
                )

    fmt = None

    if output:

        fmt = _FORMATS.get(Path(output).suffix.lower())

        if fmt is None:
            _fail("Unsupported output format. Use .json or .md")

    if wordlist and not Path(wordlist).is_file():
        _fail(f"Wordlist not found: {wordlist}")

    custom_headers: dict[str, str] = {}

    for header in headers or []:

        key, separator, value = header.partition(":")

        if not separator or not key.strip():
            _fail(f'Invalid header "{header}". Format: "Key: Value"')

        custom_headers[key.strip()] = value.strip()

    if proxy and not proxy.startswith(("http://", "https://")):
        _fail("Proxy must start with http:// or https://")

    parsed_ports = None

    if ports:

        try:
            parsed_ports = parse_ports(ports)
        except ValueError:
            _fail("Invalid ports. Example: 22 or 22,25 or 1-1000 or -")

        if not parsed_ports:
            _fail("No valid ports parsed from input.")

        if len(parsed_ports) > 5000:

            console.print(
                f"\n[warning]This will scan {len(parsed_ports)} ports on "
                f"{target}. It is slow and may trigger IDS/IPS alerts.[/warning]"
            )

            if not typer.confirm("Continue?"):
                raise typer.Exit(code=0)

    #
    # Configure
    #

    if not no_banner:
        print_banner()

    hunter = HunterX()
    config = hunter.config

    config.http.headers = custom_headers
    config.http.proxy = proxy
    config.http.verify = not insecure
    config.http.rate_limit = rate_limit

    if timeout is not None:
        config.http.timeout = timeout
        config.dns.timeout = timeout

    if retries is not None:
        config.http.retries = retries

    if threads is not None:
        config.scanner.workers = threads

    if dir_threads is not None:
        config.directory.threads = dir_threads

    config.crawler.depth = depth

    if max_pages is not None:
        config.crawler.max_pages = max_pages

    if extensions:
        config.directory.extensions = [e.lstrip(".") for e in _csv(extensions)]

    config.patchdiff.repo = repo
    config.patchdiff.commit = commit
    config.patchdiff.pr = pr
    config.patchdiff.max_candidates = max_candidates
    config.patchdiff.similarity_threshold = similarity_threshold

    if github_token is not None:
        config.patchdiff.token = github_token

    if patch_extensions:
        config.patchdiff.extensions = [e.lstrip(".") for e in _csv(patch_extensions)]

    if parsed_ports:
        config.ports.ports = parsed_ports

    #
    # Run
    #

    try:

        hunter.run(
            target=target,
            plugins=selected or None,
            custom_headers=custom_headers,
            method=method,
            wordlist=wordlist,
            fresh=fresh,
        )

    except KeyboardInterrupt:

        console.print("\n[warning]Interrupted.[/warning]")

        raise typer.Exit(code=130)

    if fmt:

        OutputManager().write(fmt, hunter.result, output)

        console.print(f"\n[success]✓ Report saved to[/success] {escape(output)}")


if __name__ == "__main__":
    app()