from __future__ import annotations

from typing import Dict, List, Optional
from datetime import datetime
from .fix_protocol import Tag, MsgType, OrderSide, OrderType, TimeInForce

SOH = "\x01"


class FIXMessage:
    def __init__(self, msg_type: MsgType):
        self.msg_type = msg_type
        self.fields: Dict[int, str] = {}

    def set(self, tag: int, value: str | int | float) -> None:
        self.fields[tag] = str(value)

    def _build_body(self, sender: str, target: str, seq_num: Optional[int] = None) -> bytes:
        # Build the body (everything after tag 9 and before checksum)
        parts: List[str] = []
        # MsgType first
        parts.append(f"35={self.msg_type.value}")
        # standard header fields (sender/target/seq/time)
        if seq_num is not None:
            parts.append(f"34={seq_num}")
        parts.append(f"49={sender}")
        parts.append(f"56={target}")
        parts.append(f"52={datetime.utcnow().strftime('%Y%m%d-%H:%M:%S.%f')[:-3]}")

        # application fields in tag order
        for tag in sorted(self.fields):
            if tag in (Tag.BeginString, Tag.BodyLength, Tag.CheckSum):
                continue
            parts.append(f"{tag}={self.fields[tag]}")

        raw = SOH.join(parts) + SOH
        return raw.encode("ascii")

    def serialize(self, sender: str, target: str, seq_num: Optional[int] = None) -> bytes:
        body = self._build_body(sender, target, seq_num)
        # body length is the length in bytes of body
        header = f"8=FIX.4.4{SOH}9={len(body)}{SOH}".encode("ascii")
        msg = header + body
        chksum = sum(b for b in msg) % 256
        trailer = f"10={chksum:03d}{SOH}".encode("ascii")
        return msg + trailer


def build_logon(
    sender: str,
    target: str,
    heartbeat: int = 30,
    seq_num: Optional[int] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    header_fields: Optional[dict[int, str]] = None,
) -> bytes:
    m = FIXMessage(MsgType.LOGON)
    # 108 = HeartBtInt
    m.set(108, heartbeat)
    # EncryptMethod (98) = 0 (none)
    m.set(98, 0)
    # include username/password if provided (tags 553/554)
    if username is not None:
        m.set(553, username)
    if password is not None:
        m.set(554, password)
    # additional header/application fields (e.g., SenderSubID 50, TargetSubID 57, or cTrader tags)
    if header_fields:
        for tag, val in header_fields.items():
            try:
                m.set(int(tag), val)
            except Exception:
                m.set(tag, val)
    return m.serialize(sender, target, seq_num)


def build_new_order_single(
    cl_ord_id: str,
    symbol: int,
    side: OrderSide,
    qty: float,
    ord_type: OrderType,
    price: Optional[float] = None,
    tif: TimeInForce = TimeInForce.DAY,
    sender: str = "SENDER",
    target: str = "TARGET",
    seq_num: Optional[int] = None,
) -> bytes:
    m = FIXMessage(MsgType.NEW_ORDER_SINGLE)
    m.set(Tag.ClOrdID, cl_ord_id)
    m.set(Tag.Symbol, symbol)
    m.set(Tag.Side, side.value)
    m.set(Tag.OrderQty, qty)
    m.set(Tag.OrdType, ord_type.value)
    if price is not None:
        m.set(Tag.Price, price)
    m.set(Tag.TimeInForce, tif.value)
    # cTrader request id for correlation
    m.set(Tag.RequestID, cl_ord_id)
    return m.serialize(sender, target, seq_num)


def build_resend_request(begin_seq_no: int, end_seq_no: int, sender: str = "SENDER", target: str = "TARGET", seq_num: int | None = None) -> bytes:
    m = FIXMessage(MsgType.RESEND_REQUEST)
    m.set(7, begin_seq_no)
    m.set(16, end_seq_no)
    return m.serialize(sender, target, seq_num)
