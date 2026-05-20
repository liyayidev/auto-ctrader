from __future__ import annotations

import asyncio
import ssl
import os
from typing import Callable, Optional
from .connection.transport import Transport
from .core.session import FixSession
from .trading.order_manager import OrderManager
from .trading.position_tracker import PositionTracker
from .trading.execution_handler import ExecutionHandler
from .core.message_builder import build_new_order_single
from .risk.risk_manager import RiskManager
from ..config.config_manager import config
from .utils.logging_config import configure_logging


class CTraderClient:
    def __init__(self, cfg: Optional[dict] = None):
        self.config = cfg or {}
        self.transport: Optional[Transport] = None
        self.session: Optional[FixSession] = None
        self.order_manager = OrderManager()
        self.position_tracker = PositionTracker()
        self.execution_handler = ExecutionHandler(self.position_tracker)
        self.execution_handler.order_manager = self.order_manager
        self.risk_manager = RiskManager()
        configure_logging(level=config.get("logging.level", "INFO"), json=config.get("logging.json", True))

    async def connect(self, host: str | None = None, port: int | None = None, sender: str = "SENDER", target: str = "TARGET", use_ssl: bool | None = None, username: str | None = None, password: str | None = None) -> None:
        host = host or config.get("connection.host")
        port = port or config.get("connection.port")
        if use_ssl is None:
            use_ssl = config.get("connection.use_ssl", True)
        self.transport = Transport(host, port, use_ssl=use_ssl)
        ssl_ctx = ssl.create_default_context() if use_ssl else None
        # pull username/password from config if not provided
        username = username or config.get("connection.username")
        password = password or config.get("connection.password")
        # override sender/target from environment or config if not provided explicitly
        if sender == "SENDER" or not sender:
            sender = os.environ.get("CTRADER_SENDER") or config.get("connection.sender") or sender
        if target == "TARGET" or not target:
            target = os.environ.get("CTRADER_TARGET") or config.get("connection.target") or target

        # build additional header fields (SenderSubID 50, TargetSubID 57, or any CTRADER_TAG_<n>)
        header_fields: dict[int, str] = {}
        ss = os.environ.get("CTRADER_SENDER_SUBID")
        if ss:
            header_fields[50] = ss
        ts = os.environ.get("CTRADER_TARGET_SUBID")
        if ts:
            header_fields[57] = ts
        # generic CTRADER_TAG_<tagnum>=value support
        for k, v in os.environ.items():
            if k.startswith("CTRADER_TAG_"):
                try:
                    tag = int(k.split("CTRADER_TAG_")[1])
                    header_fields[tag] = v
                except Exception:
                    continue

        self.session = await self.transport.connect(sender, target, ssl_context=ssl_ctx, username=username, password=password, header_fields=header_fields if header_fields else None)
        self.session.on_message = self._on_fix_message

    def _on_fix_message(self, msg) -> None:
        # route ExecutionReport to execution handler
        try:
            mt = msg.fields.get(35)
        except Exception:
            mt = None
        if mt == "8":
            # execution report
            # map fields to simple dict
            simple = {str(k): v for k, v in msg.fields.items()}
            self.execution_handler.handle_execution_report(simple)

    async def place_market_order(self, symbol: int, side, quantity: float) -> dict:
        # risk check
        self.risk_manager.validate_order(symbol, quantity)
        from .core.fix_protocol import OrderType

        o = await self.order_manager.create_order(symbol, side, quantity, OrderType.MARKET)
        raw = build_new_order_single(o.client_order_id, symbol, side, quantity, OrderType.MARKET, price=None, sender=self.session.sender if self.session else "SENDER", target=self.session.target if self.session else "TARGET", seq_num=self.session.out_seq if self.session else None)
        if self.session:
            await self.session.send_raw(raw)
        return {"client_order_id": o.client_order_id}

    async def place_limit_order(self, symbol: int, side, quantity: float, price: float, time_in_force=None) -> dict:
        self.risk_manager.validate_order(symbol, quantity)
        from .core.fix_protocol import OrderType

        o = await self.order_manager.create_order(symbol, side, quantity, OrderType.LIMIT, price=price)
        raw = build_new_order_single(o.client_order_id, symbol, side, quantity, OrderType.LIMIT, price=price, tif=time_in_force or None, sender=self.session.sender if self.session else "SENDER", target=self.session.target if self.session else "TARGET", seq_num=self.session.out_seq if self.session else None)
        if self.session:
            await self.session.send_raw(raw)
        return {"client_order_id": o.client_order_id}

    def on_execution(self, cb: Callable[[dict], None]) -> None:
        # user-facing hook: wrap order manager callbacks or position updates
        def wrapper(order_id: str, state: str, meta: dict):
            if state in ("FILLED", "PARTIALLY_FILLED"):
                cb({"order_id": order_id, "state": state, **meta})

        self.order_manager.on_update(wrapper)

    async def get_positions(self) -> list:
        return list(self.position_tracker.get_positions().values())

    async def close(self) -> None:
        if self.session:
            await self.session.logout()
        if self.transport:
            await self.transport.close()
