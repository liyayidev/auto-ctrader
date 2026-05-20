from __future__ import annotations

from typing import Dict


class RiskLimitExceededError(Exception):
    pass


class RiskManager:
    def __init__(self):
        self.max_order_size = 1.0
        self.max_position_size = 5.0
        self._symbol_limits: Dict[str, float] = {}

    def set_max_order_size(self, size: float) -> None:
        self.max_order_size = size

    def validate_order(self, symbol: int, qty: float) -> None:
        if abs(qty) > self.max_order_size:
            raise RiskLimitExceededError("Order size exceeds limit")

    def set_symbol_limit(self, symbol: str, limit: float) -> None:
        self._symbol_limits[symbol] = limit
