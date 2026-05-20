import asyncio
from ctrader_fix_trading.src.connection.transport import Transport
from ctrader_fix_trading.config.config_manager import config


async def main():
    host = config.get("connection.host")
    port = config.get("connection.port")
    t = Transport(host, port, use_ssl=config.get("connection.use_ssl", True))
    # Example: connect (won't run against real server without valid credentials)
    # await t.connect("SENDER", "TARGET")


if __name__ == "__main__":
    asyncio.run(main())
