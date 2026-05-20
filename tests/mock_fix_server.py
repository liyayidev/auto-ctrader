import asyncio

SOH = "\x01"


async def handle_client(reader, writer):
    addr = writer.get_extra_info("peername")
    while True:
        data = await reader.read(4096)
        if not data:
            break
        # echo LOGON back as heartbeat for simplicity
        text = data.decode("latin1", errors="ignore")
        if "35=A" in text:
            resp = f"8=FIX.4.4{SOH}9=12{SOH}35=0{SOH}10=000{SOH}"
            writer.write(resp.encode("latin1"))
            await writer.drain()
        if "35=D" in text:
            # send simple execution report for the order
            # parse ClOrdID
            cl = ""
            for part in text.split(SOH):
                if part.startswith("11="):
                    cl = part[3:]
            rpt = f"8=FIX.4.4{SOH}9=30{SOH}35=8{SOH}11={cl}{SOH}150=2{SOH}39=2{SOH}32=1{SOH}31=1.2345{SOH}10=000{SOH}"
            writer.write(rpt.encode("latin1"))
            await writer.drain()

    try:
        writer.close()
        await writer.wait_closed()
    except Exception:
        pass


async def run_server(host="127.0.0.1", port=7001):
    server = await asyncio.start_server(handle_client, host, port)
    return server

if __name__ == "__main__":
    asyncio.run(run_server())
