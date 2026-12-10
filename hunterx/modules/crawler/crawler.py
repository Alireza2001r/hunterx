"""
Web Crawler Engine

Breadth-first, multithreaded HTML crawler used by LinksSource.
Each fetch is a single attempt with its own short timeout and no
retry - a broken or slow link should be skipped quickly instead of
spending the full global retry/backoff budget meant for one-shot
requests (the http/directory modules).
"""

from __future__ import annotations

from queue import Queue
from threading import Lock
from threading import Thread
from urllib.parse import urljoin
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from hunterx.core.context import ScanContext


def _normalize_host(
    netloc: str,
) -> str:
    """
    Strips the port and a leading "www." so that
    https://www.example.com and https://example.com:443 are
    treated as the same host for the internal_only check.
    """

    host = netloc.split(":")[0].lower()

    if host.startswith("www."):

        host = host[4:]

    return host


class WebCrawler:

    def crawl(
        self,
        context: ScanContext,
    ) -> list[str]:

        config = context.config.crawler

        workers = context.config.scanner.workers

        root = f"https://{context.target}"

        target_host = _normalize_host(
            context.target,
        )

        queue: Queue[tuple[str, int] | None] = Queue()

        queue.put((root, 0))

        visited: set[str] = set()

        discovered: set[str] = set()

        lock = Lock()

        errors = 0

        def allowed(url: str) -> bool:

            parsed = urlparse(url)

            if parsed.scheme not in (
                "http",
                "https",
            ):
                return False

            if (
                config.internal_only
                and _normalize_host(parsed.netloc) != target_host
            ):
                return False

            return True

        def worker() -> None:

            nonlocal errors

            while True:

                item = queue.get()

                if item is None:

                    queue.task_done()

                    break

                url, depth = item

                try:

                    with lock:

                        if url in visited:
                            continue

                        if len(visited) >= config.max_pages:
                            continue

                        visited.add(url)

                    if depth > config.depth:
                        continue

                    try:

                        response = context.http.get(
                            url,
                            timeout=config.request_timeout,
                            retries=0,
                            follow_redirects=config.follow_redirects,
                        )

                    except Exception as exc:

                        with lock:

                            errors += 1

                        context.logger.debug(
                            f"Crawler skip ({type(exc).__name__}): "
                            f"{url}"
                        )

                        continue

                    content_type = response.headers.get(
                        "Content-Type",
                        "",
                    ).lower()

                    if (
                        "text/html" not in content_type
                        and "application/xhtml+xml" not in content_type
                    ):
                        continue

                    if len(response.content) > config.max_page_size:

                        context.logger.debug(
                            f"Crawler skip (too large): {url}"
                        )

                        continue

                    soup = BeautifulSoup(
                        response.text,
                        "html.parser",
                    )

                    #
                    # <a href> - followed further (BFS).
                    #

                    for tag in soup.find_all(
                        "a",
                        href=True,
                    ):

                        absolute = urljoin(
                            url,
                            tag["href"],
                        ).split("#")[0]

                        if not allowed(absolute):
                            continue

                        with lock:

                            if absolute in discovered:
                                continue

                            discovered.add(absolute)

                        queue.put(
                            (
                                absolute,
                                depth + 1,
                            )
                        )

                    #
                    # <link href> - canonical/alternate/sitemap
                    # hints, recorded but not followed further.
                    #

                    for tag in soup.find_all(
                        "link",
                        href=True,
                    ):

                        absolute = urljoin(
                            url,
                            tag["href"],
                        ).split("#")[0]

                        if not allowed(absolute):
                            continue

                        with lock:

                            discovered.add(absolute)

                    #
                    # <script src> - JS bundles, recorded for
                    # downstream modules (e.g. javascript), not
                    # queued for further HTML crawling.
                    #

                    for tag in soup.find_all(
                        "script",
                        src=True,
                    ):

                        absolute = urljoin(
                            url,
                            tag["src"],
                        ).split("#")[0]

                        if not allowed(absolute):
                            continue

                        with lock:

                            discovered.add(absolute)

                finally:

                    queue.task_done()

        threads: list[Thread] = []

        for _ in range(workers):

            thread = Thread(
                target=worker,
                daemon=True,
            )

            thread.start()

            threads.append(
                thread,
            )

        queue.join()

        for _ in range(workers):

            queue.put(None)

        for thread in threads:

            thread.join()

        if errors:

            context.logger.info(
                f"Crawler: {errors} request(s) failed or timed "
                "out and were skipped."
            )

        return sorted(
            discovered,
        )