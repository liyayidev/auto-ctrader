import asyncio


async def run_price_server(host="127.0.0.1", port=9001):
    async def handle(reader, writer):
        price = 1.1000
        try:
            while True:
                price += 0.0001
                msg = f"SYMBOL=1000|PRICE={price:.5f}\n"
                writer.write(msg.encode("ascii"))
                await writer.drain()
                await asyncio.sleep(0.05)
        except asyncio.CancelledError:
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

    server = await asyncio.start_server(handle, host, port)
    return server


if __name__ == "__main__":
    asyncio.run(run_price_server())
