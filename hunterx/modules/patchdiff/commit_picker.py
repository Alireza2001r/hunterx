"""
Patch Diff Analyzer - Security Commit Picker

When no specific commit/PR is given, scans the repository's recent
commit history for messages that look security-related and picks
the most recent match.
"""

from __future__ import annotations

from hunterx.core.config import PatchDiffConfig
from hunterx.modules.patchdiff.client import GitHubClient


class SecurityCommitPicker:

    def __init__(
        self,
        config: PatchDiffConfig,
    ) -> None:

        self.config = config

    def pick(
        self,
        client: GitHubClient,
        owner: str,
        repo: str,
    ) -> str | None:

        commits = client.get_recent_commits(
            owner,
            repo,
            limit=self.config.lookback_commits,
        )

        for commit in commits:

            message = commit.get(
                "commit",
                {},
            ).get(
                "message",
                "",
            ).lower()

            if any(
                keyword in message
                for keyword in self.config.security_keywords
            ):

                return commit["sha"]

        return None