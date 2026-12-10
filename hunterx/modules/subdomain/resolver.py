"""
Subdomain Host Resolver

Resolves candidate hostnames concurrently and drops anything that
only resolves to the wildcard DNS IP set, so wildcard catch-all
records don't flood the results with noise.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed

from hunterx.core.context import ScanContext
from hunterx.modules.subdomain.wildcard import WildcardResult


class HostResolver:

    def resolve(
        self,
        context: ScanContext,
        hosts: list[str],
        wildcard: WildcardResult,
    ) -> list[str]:

        if not hosts:
            return []

        def _check(host: str) -> str | None:

            try:

                answers = context.dns.resolve(
                    host,
                )

            except Exception:

                return None

            ips = {
                str(answer)
                for answer in answers
            }

            if wildcard.matches(ips):

                return None

            return host

        alive: list[str] = []

        with ThreadPoolExecutor(
            max_workers=context.config.scanner.workers,
        ) as executor:

            futures = [
                executor.submit(_check, host)
                for host in hosts
            ]

            for future in as_completed(futures):

                host = future.result()

                if host is not None:

                    alive.append(host)

        return sorted(alive)