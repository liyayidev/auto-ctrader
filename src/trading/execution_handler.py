from __future__ import annotations

from ..core.fix_protocol import ExecType, OrdStatus
from ..trading.position_tracker import PositionTracker


class ExecutionHandler:
    def __init__(self, position_tracker: PositionTracker):
        self.pt = position_tracker
        self.order_manager = None

    def handle_execution_report(self, report: dict) -> None:
        # Simplified handler mapping exec types to position updates
        exec_type = report.get("ExecType")
        symbol = int(report.get("Symbol", 0))
        qty = float(report.get("LastQty", 0))
        price = float(report.get("LastPx", 0))
        if exec_type in (ExecType.PARTIAL_FILL.value, ExecType.FILL.value):
            self.pt.apply_fill(symbol, qty, price)
            # propagate to order manager if available
            clid = report.get("ClOrdID") or report.get("11")
            cum_qty = float(report.get("CumQty", 0))
            if self.order_manager and clid:
                # schedule async callback if method is coroutine
                import asyncio

                coro = self.order_manager.apply_execution(clid, qty, price, cum_qty)
                asyncio.create_task(coro)
