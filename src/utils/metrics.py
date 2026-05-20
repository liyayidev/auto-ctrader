from __future__ import annotations

from typing import Dict


class Metrics:
    def __init__(self):
        self.counters: Dict[str, int] = {}

    def incr(self, name: str, amount: int = 1) -> None:
        self.counters[name] = self.counters.get(name, 0) + amount
