"""
Patch Diff Analyzer - Unified Diff Parser
"""

from __future__ import annotations

import re

from hunterx.modules.patchdiff.models import DiffHunk


_HUNK_HEADER = re.compile(
    r"^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@\s*(.*)$",
)

_SYMBOL_PATTERNS = [

    re.compile(r"^\s*def\s+(\w+)\s*\("),

    re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\("),

    re.compile(r"^\s*func\s+(\w+)\s*\("),

    re.compile(
        r"^\s*(?:public|private|protected|static|final|\s)*"
        r"[\w<>\[\],\s]+\s+(\w+)\s*\([^)]*\)\s*\{?\s*$"
    ),

]


class DiffParser:
    """
    Parses a GitHub unified-diff "patch" string into per-hunk
    structures, pulling out the function/method names touched and
    any risky-looking tokens present in the removed (pre-patch)
    lines - those removed lines are the actual vulnerable code.
    """

    def __init__(
        self,
        risky_keywords: list[str],
    ) -> None:

        self.risky_keywords = risky_keywords

    def parse(
        self,
        patch_text: str | None,
    ) -> list[DiffHunk]:

        if not patch_text:
            return []

        hunks: list[DiffHunk] = []

        current: DiffHunk | None = None

        for line in patch_text.splitlines():

            header = _HUNK_HEADER.match(line)

            if header:

                if current is not None:

                    hunks.append(current)

                current = DiffHunk(
                    header=header.group(1).strip(),
                )

                continue

            if current is None:
                continue

            if line.startswith("-") and not line.startswith("---"):

                text = line[1:]

                current.removed.append(text)

                self._collect_symbols(text, current)

                self._collect_keywords(text, current)

            elif line.startswith("+") and not line.startswith("+++"):

                text = line[1:]

                current.added.append(text)

                self._collect_symbols(text, current)

        if current is not None:

            hunks.append(current)

        return hunks

    def _collect_symbols(
        self,
        text: str,
        hunk: DiffHunk,
    ) -> None:

        for pattern in _SYMBOL_PATTERNS:

            match = pattern.match(text)

            if match:

                name = match.group(1)

                if name not in hunk.symbols:

                    hunk.symbols.append(name)

                break

    def _collect_keywords(
        self,
        text: str,
        hunk: DiffHunk,
    ) -> None:

        for keyword in self.risky_keywords:

            if keyword in text and keyword not in hunk.keywords:

                hunk.keywords.append(keyword)