import asyncio
from ctrader_fix_trading.src.core.session import FixSession


class DummyWriter:
    def __init__(self):
        self._buf = bytearray()

    def write(self, data: bytes):
        self._buf += data

    async def drain(self):
        await asyncio.sleep(0)


def test_session_send_logon():
    w = DummyWriter()
    s = FixSession("SND", "TGT", w)
    loop = asyncio.get_event_loop()
    loop.run_until_complete(s._send_logon())
    assert b"35=A" in w._buf
