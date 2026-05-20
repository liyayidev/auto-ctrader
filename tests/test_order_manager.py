import asyncio
from ctrader_fix_trading.src.trading.order_manager import OrderManager


def test_create_order():
    om = OrderManager()
    loop = asyncio.get_event_loop()
    o = loop.run_until_complete(om.create_order(1, None, 0.1, None))
    assert o.client_order_id.startswith("C-")
