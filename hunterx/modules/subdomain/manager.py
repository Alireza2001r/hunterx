from __future__ import annotations

import re

from hunterx.core.context import ScanContext

from hunterx.modules.subdomain.passive import (
    AlienVault,
    BufferOver,
    CertSpotter,
    CRTSH,
    HackerTarget,
    RapidDNS,
    URLScan,
)


_HOSTNAME_RE = re.compile(
    r"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"[a-z]{2,}$",
)


class PassiveManager:

    def __init__(self) -> None:

        self.sources = [
            CRTSH(),
            AlienVault(),
            BufferOver(),
            CertSpotter(),
            HackerTarget(),
            RapidDNS(),
            URLScan(),
        ]

    def scan(
        self,
        context: ScanContext,
    ) -> set[str]:

        hosts: set[str] = set()

        context.logger.info(
            "Running passive sources..."
        )

        target = context.target.lower()

        for source in self.sources:

            try:

                raw = source.fetch(
                    context,
                )

                valid = self._filter(
                    raw,
                    target,
                )

                hosts.update(valid)

                context.logger.success(
                    f"{source.name:<15} {len(valid)}"
                )

            except Exception as exc:

                context.logger.warning(
                    f"{source.name:<15} Failed ({exc})"
                )

        return hosts

    def _filter(
        self,
        raw_hosts: set[str],
        target: str,
    ) -> set[str]:
        """
        Passive sources (crt.sh certificate transparency logs in
        particular) often return garbage mixed in with real
        subdomains - email addresses from certificate subjects,
        wildcard markers, or hosts belonging to an entirely
        different domain that merely contains the target as a
        substring (e.g. "testexample.com" for target
        "example.com"). Only keep entries that are valid hostnames
        and are actually the target itself or a real subdomain of
        it.
        """

        valid: set[str] = set()

        for host in raw_hosts:

            host = host.strip().lower().rstrip(".")

            if host.startswith("*."):

                host = host[2:]

            if "@" in host:
                continue

            if not _HOSTNAME_RE.match(host):
                continue

            if host != target and not host.endswith(f".{target}"):
                continue

            valid.add(host)

        return valid