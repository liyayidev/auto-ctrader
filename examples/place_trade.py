"""Place a single sample trade against a real cTrader FIX server.

Usage: set environment variables or edit config/settings.yaml with connection.host, port, username, password.

WARNING: This will send live orders if used with real credentials. Test on a demo account.
"""
import asyncio
import os
import sys

HERE = os.path.dirname(os.path.dirname(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ctrader_fix_trading.src.client import CTraderClient
from ctrader_fix_trading.src.core.fix_protocol import OrderSide


async def main():
    host = os.environ.get("CTRADER_HOST")
    port = int(os.environ.get("CTRADER_PORT", "7001"))
    username = os.environ.get("CTRADER_USER")
    password = os.environ.get("CTRADER_PASS")

    client = CTraderClient()
    use_ssl_env = os.environ.get("CTRADER_USE_SSL")
    if use_ssl_env is None:
        use_ssl = True
    else:
        use_ssl = use_ssl_env.lower() not in ("0", "false", "no")
    await client.connect(host=host, port=port, sender="MYBOT", target="BROKER", use_ssl=use_ssl, username=username, password=password)
    try:
        resp = await client.place_market_order(symbol=1000, side=OrderSide.BUY, quantity=0.01)
        print("Placed order:", resp)
        await asyncio.sleep(1)
    finally:
        await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
