from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from ..core.fix_protocol import OrderSide, OrderType, TimeInForce


@dataclass
class NewOrder:
    client_order_id: str
    symbol: int
    side: OrderSide
    qty: float
    order_type: OrderType
    price: Optional[float] = None
    tif: TimeInForce = TimeInForce.DAY
