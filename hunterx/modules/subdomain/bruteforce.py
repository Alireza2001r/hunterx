"""
Subdomain Bruteforce Engine
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed

import dns.resolver

from hunterx.core.context import ScanContext


class Bruteforce:
    """
    Resolves candidate hostnames built from a wordlist against the
    target domain. NXDOMAIN is a definitive "doesn't exist" and is
    never retried; any other resolver failure (timeout, SERVFAIL,
    etc.) is retried up to `scanner.retries` times so a transient
    hiccup doesn't silently drop a real subdomain.
    """

    def _resolve(
        self,
        context: ScanContext,
        host: str,
    ) -> str | None:

        retries = context.config.scanner.retries

        for attempt in range(retries + 1):

            try:

                context.dns.resolve(host)

                return host

            except dns.resolver.NXDOMAIN:

                return None

            except Exception:

                if attempt >= retries:
                    return None

        return None

    def scan(
        self,
        context: ScanContext,
        words: list[str],
    ) -> list[str]:

        hosts = sorted(
            {
                f"{word}.{context.target}"
                for word in words
                if word
            }
        )

        found: list[str] = []

        with ThreadPoolExecutor(
            max_workers=context.config.scanner.workers,
        ) as executor:

            futures = [
                executor.submit(
                    self._resolve,
                    context,
                    host,
                )
                for host in hosts
            ]

            for future in as_completed(futures):

                result = future.result()

                if result:

                    found.append(result)

        return sorted(found)