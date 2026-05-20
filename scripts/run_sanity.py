import sys
import os

# Ensure package root is on path
HERE = os.path.dirname(os.path.dirname(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from src.core.message_builder import build_logon, build_new_order_single
from src.core.message_parser import FIXParser
from src.core.fix_protocol import OrderSide, OrderType


def run():
    print("Running sanity checks...")
    raw = build_logon("SND", "TGT", heartbeat=30)
    assert b"8=FIX.4.4" in raw and b"35=A" in raw
    print("Logon build OK")

    new = build_new_order_single("C123", 1000, OrderSide.BUY, 0.01, OrderType.MARKET, sender="SND", target="TGT")
    assert b"35=D" in new and b"11=C123" in new
    print("NewOrderSingle build OK")

    p = FIXParser()
    msgs = p.feed_data(new)
    assert len(msgs) == 1 and msgs[0].msg_type == "D"
    print("Parser roundtrip OK")


if __name__ == "__main__":
    run()
