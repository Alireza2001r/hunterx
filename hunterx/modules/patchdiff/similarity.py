"""
Patch Diff Analyzer - Similarity Engine

Given the patched files' hunks (removed code, touched symbols,
risky keywords), scans the rest of the repository for files that
look like they share the same vulnerable pattern but weren't
touched by the patch - candidates worth a manual review.

Note: the fuzzy-match step is O(files x lines x blocks), bounded
by `max_file_size` and run concurrently across `workers` threads.
Fine for an offline analysis tool; not meant to be real-time.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import as_completed
from difflib import SequenceMatcher

from hunterx.core.config import PatchDiffConfig
from hunterx.modules.patchdiff.client import GitHubClient
from hunterx.modules.patchdiff.models import DiffHunk
from hunterx.modules.patchdiff.models import SimilarCandidate


class SimilarityScanner:

    def __init__(
        self,
        config: PatchDiffConfig,
    ) -> None:

        self.config = config

    def scan(
        self,
        client: GitHubClient,
        owner: str,
        repo: str,
        ref: str,
        tree: list[dict],
        hunks: list[DiffHunk],
        patched_paths: set[str],
    ) -> list[SimilarCandidate]:

        if not hunks:
            return []

        keywords = sorted(
            {
                keyword
                for hunk in hunks
                for keyword in hunk.keywords
            }
        )

        symbols = sorted(
            {
                symbol
                for hunk in hunks
                for symbol in hunk.symbols
            }
        )

        reference_blocks = [
            "\n".join(hunk.removed)
            for hunk in hunks
            if hunk.removed
        ]

        candidates = [

            entry["path"]

            for entry in tree

            if entry.get("type") == "blob"

            and entry["path"] not in patched_paths

            and self._matches_extension(entry["path"])

            and entry.get("size", 0) <= self.config.max_file_size

        ]

        results: list[SimilarCandidate] = []

        def _inspect(path: str) -> SimilarCandidate | None:

            content = client.get_raw_file(
                owner,
                repo,
                ref,
                path,
            )

            if not content:
                return None

            return self._evaluate(
                path,
                content,
                keywords,
                symbols,
                reference_blocks,
            )

        with ThreadPoolExecutor(
            max_workers=self.config.workers,
        ) as executor:

            futures = [
                executor.submit(_inspect, path)
                for path in candidates
            ]

            for future in as_completed(futures):

                candidate = future.result()

                if candidate is not None:

                    results.append(candidate)

        results.sort(
            key=lambda item: item.score,
            reverse=True,
        )

        return results[: self.config.max_candidates]

    def _matches_extension(
        self,
        path: str,
    ) -> bool:

        if "." not in path:
            return False

        extension = path.rsplit(".", 1)[-1].lower()

        return extension in self.config.extensions

    def _evaluate(
        self,
        path: str,
        content: str,
        keywords: list[str],
        symbols: list[str],
        reference_blocks: list[str],
    ) -> SimilarCandidate | None:

        #
        # 1. Risky keyword reuse - same dangerous call appears in a
        #    file the patch never touched.
        #

        for keyword in keywords:

            if keyword in content:

                return SimilarCandidate(
                    path=path,
                    score=0.65,
                    reason=f"contains risky pattern: {keyword}",
                    snippet=self._snippet(content, keyword),
                )

        #
        # 2. Same function/method name reused elsewhere - often a
        #    copy-pasted implementation that got the same bug.
        #

        for symbol in symbols:

            if symbol and f"{symbol}(" in content:

                return SimilarCandidate(
                    path=path,
                    score=0.55,
                    reason=f"reuses symbol: {symbol}()",
                    snippet=self._snippet(content, symbol),
                )

        #
        # 3. Fuzzy match against the actual removed (vulnerable)
        #    code block - catches near-identical duplicated logic
        #    with no shared naming.
        #

        best_score = 0.0

        best_chunk = ""

        lines = content.splitlines()

        for block in reference_blocks:

            block_lines = [
                line
                for line in block.splitlines()
                if line.strip()
            ]

            if not block_lines:
                continue

            window = len(block_lines)

            for index in range(len(lines) - window + 1):

                chunk = "\n".join(
                    lines[index: index + window]
                )

                ratio = SequenceMatcher(
                    None,
                    block,
                    chunk,
                ).ratio()

                if ratio > best_score:

                    best_score = ratio

                    best_chunk = chunk

        if best_score >= self.config.similarity_threshold:

            return SimilarCandidate(
                path=path,
                score=round(best_score, 2),
                reason="similar code to the patched (vulnerable) block",
                snippet=best_chunk.strip()[:200],
            )

        return None

    @staticmethod
    def _snippet(
        content: str,
        needle: str,
    ) -> str:

        index = content.find(needle)

        if index == -1:
            return ""

        start = max(0, index - 40)

        end = min(len(content), index + 80)

        return content[start:end].replace("\n", " ").strip()