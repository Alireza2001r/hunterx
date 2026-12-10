"""
Wildcard DNS Detection
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from dataclasses import field

from hunterx.core.context import ScanContext


@dataclass(slots=True)
class WildcardResult:

    detected: bool = False

    ips: set[str] = field(default_factory=set)

    def matches(
        self,
        ips: set[str],
    ) -> bool:
        """
        True if every IP a host resolved to is also a wildcard IP -
        meaning the host is indistinguishable from catch-all noise.
        """

        return bool(ips) and ips.issubset(self.ips)


class WildcardDetector:
    """
    Detects wildcard DNS by probing several random, virtually
    guaranteed-nonexistent subdomains. A single probe can false
    negative (round-robin catch-all, transient failure), so we
    probe multiple times and union the resolved IPs.
    """

    PROBES = 3

    def detect(
        self,
        context: ScanContext,
    ) -> WildcardResult:

        result = WildcardResult()

        for _ in range(self.PROBES):

            random_host = (
                f"hunterx-{uuid.uuid4().hex[:16]}.{context.target}"
            )

            try:

                answers = context.dns.resolve(
                    random_host,
                )

                result.ips.update(
                    str(answer)
                    for answer in answers
                )

            except Exception:

                continue

        result.detected = bool(result.ips)

        return result