"""
Subdomain Scanner
"""

from __future__ import annotations

import time

from hunterx.cli.tables import key_value
from hunterx.cli.tables import simple

from hunterx.core.context import ScanContext

from hunterx.modules.subdomain.wordlist import Wordlist
from hunterx.modules.subdomain.bruteforce import Bruteforce
from hunterx.modules.subdomain.manager import PassiveManager
from hunterx.modules.subdomain.resolver import HostResolver
from hunterx.modules.subdomain.wildcard import WildcardDetector


class SubdomainScanner:

    def __init__(self) -> None:

        self.wordlist = Wordlist()

        self.detector = WildcardDetector()

        self.bruteforce = Bruteforce()

        self.passive = PassiveManager()

        self.resolver = HostResolver()

    def scan(
        self,
        context: ScanContext,
    ) -> list[str]:

        start = time.perf_counter()

        wildcard = self.detector.detect(
            context,
        )

        if wildcard.detected:

            context.logger.warning(
                f"Wildcard DNS detected ({len(wildcard.ips)} "
                "catch-all IP(s)) - results will be filtered "
                "against it."
            )

        passive_hosts = self.passive.scan(
            context,
        )

        words = self.wordlist.load()

        brute_hosts = self.bruteforce.scan(
            context,
            words,
        )

        candidates = sorted(
            set(passive_hosts) | set(brute_hosts)
        )

        hosts = (
            self.resolver.resolve(
                context,
                candidates,
                wildcard,
            )
            if wildcard.detected
            else candidates
        )

        elapsed = (
            time.perf_counter()
            - start
        )

        key_value(
            "Discovery Summary",
            [
                (
                    "Target",
                    context.target,
                ),
                (
                    "Wordlist",
                    f"{len(words)} entries",
                ),
                (
                    "Wildcard DNS",
                    f"Detected ({len(wildcard.ips)} IP(s))"
                    if wildcard.detected
                    else "Not Detected",
                ),
                (
                    "Passive Sources",
                    str(len(passive_hosts)),
                ),
                (
                    "Bruteforce",
                    str(len(brute_hosts)),
                ),
                (
                    "Filtered (wildcard noise)",
                    str(len(candidates) - len(hosts)),
                ),
                (
                    "Total Subdomains",
                    str(len(hosts)),
                ),
                (
                    "Elapsed",
                    f"{elapsed:.2f}s",
                ),
            ],
        )

        if hosts:

            simple(
                "Discovered Subdomains",
                "Host",
                hosts,
            )

        else:

            context.logger.warning(
                "No subdomains found."
            )

        return hosts