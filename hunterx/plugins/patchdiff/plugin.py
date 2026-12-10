from __future__ import annotations

from hunterx.cli.tables import key_value
from hunterx.cli.tables import patch_diff_candidates
from hunterx.cli.tables import patched_files

from hunterx.core.context import ScanContext
from hunterx.modules.patchdiff.analyzer import PatchDiffAnalyzer
from hunterx.plugins.base import Plugin


class PatchDiffPlugin(Plugin):

    name = "patch-diff-analyzer"

    depends_on = ["crawler"]

    def __init__(self) -> None:

        self.analyzer = PatchDiffAnalyzer()

    def run(
        self,
        context: ScanContext,
    ) -> None:

        self.analyzer.config = context.config.patchdiff

        self.analyzer.parser.risky_keywords = (
            context.config.patchdiff.risky_keywords
        )

        self.analyzer.similarity.config = context.config.patchdiff

        self.analyzer.picker.config = context.config.patchdiff

        if not context.config.patchdiff.enabled:
            return

        context.logger.info(
            "Looking for a GitHub repository behind this target..."
        )

        result = self.analyzer.analyze_for_target(
            context,
        )

        if result is None:

            context.logger.warning(
                "Could not identify a GitHub repository for this "
                "target. Pass --repo owner/name to set it manually."
            )

            return

        context.result.patchdiff = result

        if not result.patched_files:

            context.logger.warning(
                result.source
                or "No patch could be analyzed for this repository."
            )

            self.save_workspace(
                context,
                result,
            )

            return

        context.logger.success(
            f"Analyzing {result.source} in {result.repo}"
        )

        key_value(
            "Patch Diff Summary",
            [
                (
                    "Repository",
                    result.repo,
                ),
                (
                    "Source",
                    result.source,
                ),
                (
                    "Ref Scanned",
                    result.ref,
                ),
                (
                    "Files Patched",
                    str(len(result.patched_files)),
                ),
                (
                    "Risky Keywords Found",
                    str(len(result.risky_keywords)),
                ),
                (
                    "Files Scanned",
                    str(result.files_scanned),
                ),
                (
                    "Repo Tree",
                    "Truncated (large repo)"
                    if result.truncated_tree
                    else "Complete",
                ),
                (
                    "Suggested Candidates",
                    str(len(result.candidates)),
                ),
            ],
        )

        patched_files(
            "Patched Files",
            result.patched_files,
        )

        if result.candidates:

            context.logger.warning(
                f"{len(result.candidates)} unpatched path(s) look "
                "related - review manually before assuming they're "
                "safe."
            )

            patch_diff_candidates(
                "Suggested Paths for Manual Review",
                result.candidates,
            )

        else:

            context.logger.success(
                "No similar unpatched paths found."
            )

        self.save_workspace(
            context,
            result,
        )