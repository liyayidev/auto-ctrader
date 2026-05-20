from __future__ import annotations

class PositionLimits:
    def __init__(self):
        self.max_long = {}
        self.max_short = {}

    def set_max_long(self, symbol: int, qty: float) -> None:
        self.max_long[symbol] = qty

    def set_max_short(self, symbol: int, qty: float) -> None:
        self.max_short[symbol] = qty
