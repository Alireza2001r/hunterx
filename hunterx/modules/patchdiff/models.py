"""
Patch Diff Analyzer - Result Models
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field


@dataclass(slots=True)
class DiffHunk:

    header: str = ""

    removed: list[str] = field(default_factory=list)

    added: list[str] = field(default_factory=list)

    symbols: list[str] = field(default_factory=list)

    keywords: list[str] = field(default_factory=list)


@dataclass(slots=True)
class PatchedFile:

    path: str = ""

    status: str = ""

    additions: int = 0

    deletions: int = 0

    hunks: list[DiffHunk] = field(default_factory=list)


@dataclass(slots=True)
class SimilarCandidate:

    path: str = ""

    score: float = 0.0

    reason: str = ""

    snippet: str = ""


@dataclass(slots=True)
class PatchDiffResult:

    repo: str = ""

    ref: str = ""

    source: str = ""

    truncated_tree: bool = False

    patched_files: list[PatchedFile] = field(default_factory=list)

    risky_keywords: list[str] = field(default_factory=list)

    candidates: list[SimilarCandidate] = field(default_factory=list)

    files_scanned: int = 0