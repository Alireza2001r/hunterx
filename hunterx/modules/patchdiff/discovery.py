"""
Patch Diff Analyzer - GitHub Repository Discovery

Tries to find the GitHub repository behind a scanned domain so the
user doesn't need to supply it manually:

  1. Links already discovered by the crawler/javascript modules
     (github.com/<owner>/<repo> mentioned anywhere on the site -
     footer links, "Edit on GitHub", docs, open-source badges).
  2. GitHub's own search API, matching the domain against each
     repository's "homepage" field.

Returns "owner/repo" or None if nothing could be found.
"""

from __future__ import annotations

import re

from hunterx.core.context import ScanContext
from hunterx.modules.patchdiff.client import GitHubClient


_GITHUB_REPO_RE = re.compile(
    r"github\.com/([A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)"
    r"/([A-Za-z0-9._-]+?)(?:\.git)?(?:[/#?]|$)",
)

#
# Path segments that look like "owner/repo" but are actually
# GitHub platform pages, not real repositories.
#

_IGNORED_OWNERS = {
    "sponsors",
    "marketplace",
    "apps",
    "features",
    "about",
    "orgs",
    "topics",
    "collections",
    "settings",
    "notifications",
    "issues",
    "pulls",
}


class RepoDiscovery:

    def find(
        self,
        context: ScanContext,
        client: GitHubClient,
    ) -> str | None:

        from_links = self._from_discovered_links(
            context,
        )

        if from_links:

            return from_links

        return self._from_github_search(
            context,
            client,
        )

    def _from_discovered_links(
        self,
        context: ScanContext,
    ) -> str | None:

        haystacks = [

            *context.result.crawler.urls,

            *context.result.crawler.sitemap,

            *context.result.javascript.urls,

            *context.result.javascript.endpoints,

        ]

        candidates: dict[str, int] = {}

        for url in haystacks:

            match = _GITHUB_REPO_RE.search(url)

            if not match:
                continue

            owner, repo = match.group(1), match.group(2)

            if owner.lower() in _IGNORED_OWNERS:
                continue

            key = f"{owner}/{repo}"

            candidates[key] = candidates.get(key, 0) + 1

        if not candidates:
            return None

        #
        # Most frequently referenced repo wins - a single footer
        # link to an unrelated personal project is less likely to
        # repeat across pages than the project's actual repo.
        #

        return max(
            candidates,
            key=candidates.get,
        )

    def _from_github_search(
        self,
        context: ScanContext,
        client: GitHubClient,
    ) -> str | None:

        domain = context.target.lower().removeprefix("www.")

        try:

            return client.search_repository_by_homepage(
                domain,
            )

        except Exception:

            return None