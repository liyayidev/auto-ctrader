import asyncio
from ctrader_fix_trading.src.core.message_builder import build_logon
from ctrader_fix_trading.src.core.message_parser import FIXParser
from ctrader_fix_trading.tests.mock_fix_server import run_server
from ctrader_fix_trading.src.client import CTraderClient
from ctrader_fix_trading.src.core.fix_protocol import OrderSide


async def integration_flow():
    server = await run_server(host="127.0.0.1", port=7001)
    client = CTraderClient()
    await client.connect(host="127.0.0.1", port=7001, sender="SND", target="TGT", use_ssl=False)
    res = await client.place_market_order(symbol=1000, side=OrderSide.BUY, quantity=0.01)
    # allow some time for mock server to respond and execution handler to process
    await asyncio.sleep(0.2)
    positions = await client.get_positions()
    await client.close()
    server.close()
    await server.wait_closed()
    assert isinstance(res.get("client_order_id"), str)


def test_integration_runner():
    asyncio.get_event_loop().run_until_complete(integration_flow())
