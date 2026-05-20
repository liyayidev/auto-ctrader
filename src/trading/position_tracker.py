from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Position:
    symbol: int
    quantity: float = 0.0
    avg_price: float = 0.0


class PositionTracker:
    def __init__(self):
        self._positions: Dict[int, Position] = {}

    def apply_fill(self, symbol: int, qty: float, price: float) -> None:
        pos = self._positions.get(symbol)
        if not pos:
            pos = Position(symbol=symbol, quantity=0.0, avg_price=0.0)
            self._positions[symbol] = pos
        # simple average price update for same-side fills
        total_cost = pos.avg_price * pos.quantity + price * qty
        pos.quantity += qty
        if pos.quantity != 0:
            pos.avg_price = total_cost / pos.quantity

    def get_positions(self) -> Dict[int, Position]:
        return dict(self._positions)
