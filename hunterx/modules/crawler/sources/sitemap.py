from __future__ import annotations

from hunterx.core.context import ScanContext
from hunterx.modules.crawler.sitemap import SitemapParser
from hunterx.modules.crawler.source import CrawlerSource


class SitemapSource(CrawlerSource):

    name = "sitemap.xml"

    field = "sitemap"

    #
    # Caps how many sitemap files (root + nested sitemap-index
    # entries) we'll follow, to avoid chasing a pathological or
    # malicious sitemap chain forever.
    #

    MAX_SITEMAPS = 10

    def __init__(self) -> None:

        self.parser = SitemapParser()

    def fetch(
        self,
        context: ScanContext,
    ) -> list[str]:

        root = f"https://{context.target}/sitemap.xml"

        urls: set[str] = set()

        seen: set[str] = set()

        pending = [root]

        while pending and len(seen) < self.MAX_SITEMAPS:

            url = pending.pop(0)

            if url in seen:
                continue

            seen.add(url)

            xml = self._download(
                context,
                url,
            )

            if xml is None:
                continue

            for entry in self.parser.parse(xml):

                if (
                    entry.endswith(".xml")
                    and "sitemap" in entry.lower()
                ):

                    pending.append(entry)

                else:

                    urls.add(entry)

        return sorted(
            urls,
        )

    def _download(
        self,
        context: ScanContext,
        url: str,
    ) -> str | None:

        config = context.config.crawler

        try:

            response = context.http.get(
                url,
                timeout=config.request_timeout,
                retries=0,
                follow_redirects=config.follow_redirects,
            )

        except Exception as exc:

            context.logger.debug(
                f"sitemap fetch failed "
                f"({type(exc).__name__}): {url}"
            )

            return None

        if response.status_code != 200:
            return None

        return response.text