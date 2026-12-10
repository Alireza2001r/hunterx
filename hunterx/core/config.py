"""
HunterX Configuration
"""

from __future__ import annotations

from dataclasses import dataclass, field

from hunterx.modules.patchdiff.config import DEFAULT_EXTENSIONS
from hunterx.modules.patchdiff.config import RISKY_KEYWORDS
from hunterx.modules.patchdiff.config import SECURITY_COMMIT_KEYWORDS


@dataclass(slots=True)
class DNSConfig:

    timeout: float = 2.0

    lifetime: float = 2.0

    nameservers: list[str] = field(
        default_factory=lambda: [
            "1.1.1.1",
            "8.8.8.8",
            "9.9.9.9",
        ]
    )


@dataclass(slots=True)
class ScannerConfig:

    workers: int = 50

    retries: int = 2


@dataclass(slots=True)
class HTTPConfig:

    timeout: float = 10.0

    follow_redirects: bool = True

    retries: int = 3

    backoff: float = 0.5

    # Requests per second on the shared client; None = unlimited.
    rate_limit: float | None = None

    proxy: str | None = None

    verify: bool = True

    headers: dict[str, str] = field(
        default_factory=dict,
    )


@dataclass(slots=True)
class CrawlerConfig:

    depth: int = 2

    max_pages: int = 100

    follow_redirects: bool = True

    internal_only: bool = True

    #
    # Per-request timeout used only by the crawler's own fetches
    # (links, robots.txt, sitemap.xml). Deliberately shorter than
    # http.timeout and always paired with retries=0 - a crawl hits
    # many URLs, so a single slow/dead one should be skipped fast,
    # not retried with exponential backoff.
    #

    request_timeout: float = 8.0

    #
    # Skip pages larger than this (bytes) instead of parsing them -
    # protects against accidentally crawling into huge binary/text
    # responses mislabeled as HTML.
    #

    max_page_size: int = 3_000_000


@dataclass(slots=True)
class DirectoryConfig:

    follow_redirects: bool = False

    wordlist: str | None = None

    threads: int | None = None

    extensions: list[str] = field(
        default_factory=list,
    )

    include_status: tuple[int, ...] = (
        200,
        204,
        301,
        302,
        307,
        308,
        401,
        403,
    )

    exclude_status: tuple[int, ...] = ()


@dataclass(slots=True)
class PortsConfig:

    ports: list[int] | None = None


@dataclass(slots=True)
class PatchDiffConfig:

    enabled: bool = True

    #
    # "owner/repo" override - skips auto-discovery entirely.
    #

    repo: str | None = None

    commit: str | None = None

    pr: int | None = None

    token: str | None = None

    extensions: list[str] = field(
        default_factory=lambda: list(DEFAULT_EXTENSIONS),
    )

    risky_keywords: list[str] = field(
        default_factory=lambda: list(RISKY_KEYWORDS),
    )

    security_keywords: list[str] = field(
        default_factory=lambda: list(SECURITY_COMMIT_KEYWORDS),
    )

    #
    # How many recent commits to scan for security-related
    # messages when neither --commit nor --pr is given.
    #

    lookback_commits: int = 50

    max_candidates: int = 25

    similarity_threshold: float = 0.72

    max_file_size: int = 300_000

    workers: int = 15

    timeout: float = 20.0


@dataclass(slots=True)
class Config:

    dns: DNSConfig = field(
        default_factory=DNSConfig
    )

    scanner: ScannerConfig = field(
        default_factory=ScannerConfig
    )

    http: HTTPConfig = field(
        default_factory=HTTPConfig
    )

    crawler: CrawlerConfig = field(
        default_factory=CrawlerConfig
    )

    directory: DirectoryConfig = field(
        default_factory=DirectoryConfig,
    )

    ports: PortsConfig = field(
        default_factory=PortsConfig
    )

    patchdiff: PatchDiffConfig = field(
        default_factory=PatchDiffConfig,
    )