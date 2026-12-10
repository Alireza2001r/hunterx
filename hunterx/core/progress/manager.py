from __future__ import annotations


class ProgressManager:
    """
    Tracks plugin position. Headers are printed by LoggerHook.
    """

    def __init__(self) -> None:

        self.total = 0
        self.current = 0

    def start(
        self,
        total: int,
    ) -> None:

        self.total = total
        self.current = 0

    def plugin(
        self,
        name: str,
    ) -> None:

        self.current += 1

    def finish(self) -> None:

        pass