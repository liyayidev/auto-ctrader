from ctrader_fix_trading.src.core.message_builder import build_logon, build_new_order_single
from ctrader_fix_trading.src.core.fix_protocol import OrderSide, OrderType


def test_build_logon():
    raw = build_logon("SND", "TGT", heartbeat=30)
    assert b"8=FIX.4.4" in raw
    assert b"35=A" in raw
    assert b"10=" in raw


def test_build_new_order():
    raw = build_new_order_single(
        cl_ord_id="C123", symbol=1000, side=OrderSide.BUY, qty=0.01, ord_type=OrderType.MARKET, sender="SND", target="TGT"
    )
    assert b"35=D" in raw
    assert b"11=C123" in raw
    assert b"54=1" in raw
