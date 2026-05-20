"""Real-world example: stream quotes and execute trades using CTraderClient.

This example runs a mock price server that emits ticks and a mock FIX server (already included).
The bot subscribes to ticks and places market orders when a simple threshold signal triggers.
"""
import sys
import os
import asyncio

HERE = os.path.dirname(os.path.dirname(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ctrader_fix_trading.src.client import CTraderClient
from ctrader_fix_trading.src.core.fix_protocol import OrderSide


async def mock_price_server(host: str = "127.0.0.1", port: int = 9001):
    """Simple TCP price server that emits ticks every 0.1s."""

    async def handle(reader, writer):
        price = 1.1000
        try:
            while True:
                price += (0.0001)
                msg = f"SYMBOL=1000|PRICE={price:.5f}\n"
                writer.write(msg.encode("ascii"))
                await writer.drain()
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    server = await asyncio.start_server(handle, host, port)
    return server


async def price_listener(host: str = "127.0.0.1", port: int = 9001, on_tick=None):
    reader, writer = await asyncio.open_connection(host, port)
    try:
        while True:
            line = await reader.readline()
            if not line:
                break
            text = line.decode("ascii").strip()
            parts = dict(part.split("=") for part in text.split("|"))
            if on_tick:
                await on_tick(parts)
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass


async def bot_main():
    # start mock price server
    price_srv = await mock_price_server()
    print("Mock price server running on 9001")
    # start mock FIX server from tests
    from ctrader_fix_trading.tests.mock_fix_server import run_server as run_fix_server

    fix_srv = await run_fix_server(host="127.0.0.1", port=7001)
    print("Mock FIX server running on 7001")

    client = CTraderClient()
    # connect to mock FIX server
    await client.connect(host="127.0.0.1", port=7001, sender="BOT", target="EX", use_ssl=False)

    async def on_tick(tick):
        price = float(tick["PRICE"])
        # very simple strategy: buy once when price crosses threshold
        if price > 1.1005:
            print(f"Placing market buy at {price}")
            await client.place_market_order(symbol=1000, side=OrderSide.BUY, quantity=0.01)
            # stop after placing order
            await asyncio.sleep(0.5)
            await client.close()
            price_srv.close()
            await price_srv.wait_closed()
            fix_srv.close()
            await fix_srv.wait_closed()
            asyncio.get_event_loop().stop()

    # run listener and let it place trades
    listener_task = asyncio.create_task(price_listener(on_tick=on_tick))
    try:
        await listener_task
    except asyncio.CancelledError:
        pass


if __name__ == "__main__":
    try:
        asyncio.run(bot_main())
    except KeyboardInterrupt:
        pass
