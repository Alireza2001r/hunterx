"""
Patch Diff Analyzer - Orchestrator
"""

from __future__ import annotations

from hunterx.core.config import PatchDiffConfig
from hunterx.core.context import ScanContext
from hunterx.modules.patchdiff.client import GitHubClient
from hunterx.modules.patchdiff.commit_picker import SecurityCommitPicker
from hunterx.modules.patchdiff.discovery import RepoDiscovery
from hunterx.modules.patchdiff.models import PatchDiffResult
from hunterx.modules.patchdiff.models import PatchedFile
from hunterx.modules.patchdiff.parser import DiffParser
from hunterx.modules.patchdiff.similarity import SimilarityScanner


class PatchDiffAnalyzer:

    def __init__(
        self,
        config: PatchDiffConfig | None = None,
    ) -> None:

        self.config = config or PatchDiffConfig()

        self.parser = DiffParser(
            self.config.risky_keywords,
        )

        self.similarity = SimilarityScanner(
            self.config,
        )

        self.discovery = RepoDiscovery()

        self.picker = SecurityCommitPicker(
            self.config,
        )

    def analyze_for_target(
        self,
        context: ScanContext,
    ) -> PatchDiffResult | None:
        """
        High-level entry point used by the plugin. Figures out the
        GitHub repo (user override or auto-discovery) and which
        patch to analyze (user override or the most recent
        security-flagged commit), then runs the full pipeline.

        Returns None only when no GitHub repository could be
        identified at all. If a repo is found but no analyzable
        patch exists, a PatchDiffResult with empty patched_files
        and an explanatory `source` is returned instead.
        """

        client = GitHubClient(
            token=self.config.token,
            timeout=self.config.timeout,
        )

        try:

            repo_full = (
                self.config.repo
                or self.discovery.find(
                    context,
                    client,
                )
            )

            if not repo_full or "/" not in repo_full:

                return None

            owner, name = repo_full.split(
                "/",
                1,
            )

            commit = self.config.commit

            pr = self.config.pr

            if not commit and pr is None:

                commit = self.picker.pick(
                    client,
                    owner,
                    name,
                )

                if not commit:

                    return PatchDiffResult(
                        repo=repo_full,
                        source=(
                            "no security-related commit found in "
                            f"the last {self.config.lookback_commits} "
                            "commits"
                        ),
                    )

            return self._analyze(
                client,
                owner,
                name,
                commit=commit,
                pr=pr,
            )

        finally:

            client.close()

    def _analyze(
        self,
        client: GitHubClient,
        owner: str,
        repo: str,
        commit: str | None = None,
        pr: int | None = None,
        ref: str | None = None,
    ) -> PatchDiffResult:

        if pr is not None:

            raw_files = client.get_pull_files(
                owner,
                repo,
                pr,
            )

            source = f"PR #{pr}"

        else:

            commit_data = client.get_commit(
                owner,
                repo,
                commit,
            )

            raw_files = commit_data.get(
                "files",
                [],
            )

            source = f"commit {commit[:12]}"

        resolved_ref = (
            ref
            or commit
            or client.get_default_branch(
                owner,
                repo,
            )
        )

        patched_files: list[PatchedFile] = []

        risky_keywords: set[str] = set()

        for entry in raw_files:

            hunks = self.parser.parse(
                entry.get("patch"),
            )

            for hunk in hunks:

                risky_keywords.update(hunk.keywords)

            patched_files.append(
                PatchedFile(
                    path=entry["filename"],
                    status=entry.get("status", "modified"),
                    additions=entry.get("additions", 0),
                    deletions=entry.get("deletions", 0),
                    hunks=hunks,
                )
            )

        patched_paths = {
            patched.path
            for patched in patched_files
        }

        tree, truncated = client.get_tree(
            owner,
            repo,
            resolved_ref,
        )

        all_hunks = [
            hunk
            for patched in patched_files
            for hunk in patched.hunks
        ]

        candidates = self.similarity.scan(
            client,
            owner,
            repo,
            resolved_ref,
            tree,
            all_hunks,
            patched_paths,
        )

        return PatchDiffResult(
            repo=f"{owner}/{repo}",
            ref=resolved_ref,
            source=source,
            truncated_tree=truncated,
            patched_files=patched_files,
            risky_keywords=sorted(risky_keywords),
            candidates=candidates,
            files_scanned=len(tree),
        )