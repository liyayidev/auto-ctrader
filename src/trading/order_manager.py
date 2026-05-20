from __future__ import annotations

import asyncio
import uuid
from typing import Dict, Callable, Optional
from .order_types import NewOrder
from ..core.fix_protocol import OrdStatus


class OrderError(Exception):
    pass


class OrderState:
    PENDING = "PENDING"
    WORKING = "WORKING"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    REJECTED = "REJECTED"


class OrderManager:
    def __init__(self):
        self._orders: Dict[str, NewOrder] = {}
        self._meta: Dict[str, Dict] = {}
        self._lock = asyncio.Lock()
        self._callbacks: list[Callable[[str, str, dict], None]] = []

    def _gen_client_id(self) -> str:
        return f"C-{uuid.uuid4().hex[:12]}"

    async def create_order(self, symbol: int, side, qty: float, order_type, price: float | None = None) -> NewOrder:
        async with self._lock:
            cid = self._gen_client_id()
            o = NewOrder(client_order_id=cid, symbol=symbol, side=side, qty=qty, order_type=order_type, price=price)
            self._orders[cid] = o
            self._meta[cid] = {"state": OrderState.PENDING, "cum_qty": 0.0, "last_price": None}
            # notify pending
            for cb in self._callbacks:
                cb(cid, OrderState.PENDING, {})
            return o

    async def cancel_order(self, client_order_id: str) -> None:
        async with self._lock:
            if client_order_id not in self._orders:
                raise OrderError("Unknown order")
            self._meta.setdefault(client_order_id, {})["state"] = OrderState.CANCELED
            for cb in self._callbacks:
                cb(client_order_id, OrderState.CANCELED, {})

    async def modify_order(self, client_order_id: str, price: float | None = None, qty: float | None = None) -> None:
        async with self._lock:
            if client_order_id not in self._orders:
                raise OrderError("Unknown order")
            o = self._orders[client_order_id]
            if price is not None:
                o.price = price
            if qty is not None:
                o.qty = qty
            for cb in self._callbacks:
                cb(client_order_id, "MODIFIED", {"price": price, "qty": qty})

    def on_update(self, cb: Callable[[str, str, dict], None]) -> None:
        self._callbacks.append(cb)

    async def apply_execution(self, client_order_id: str, last_qty: float, last_px: float, cum_qty: float) -> None:
        async with self._lock:
            if client_order_id not in self._orders:
                return
            meta = self._meta.setdefault(client_order_id, {})
            meta["cum_qty"] = cum_qty
            meta["last_price"] = last_px
            # determine state
            o = self._orders[client_order_id]
            if cum_qty >= o.qty:
                meta["state"] = OrderState.FILLED
            else:
                meta["state"] = OrderState.PARTIALLY_FILLED
            for cb in self._callbacks:
                cb(client_order_id, meta["state"], {"last_qty": last_qty, "last_px": last_px, "cum_qty": cum_qty})
