import asyncio
from ctrader_fix_trading.src.core.session import FixSession
from ctrader_fix_trading.src.core.message_builder import FIXMessage
from ctrader_fix_trading.src.core.fix_protocol import MsgType


class DummyWriter:
    def __init__(self):
        self._buf = bytearray()

    def write(self, data: bytes):
        self._buf += data

    async def drain(self):
        await asyncio.sleep(0)


def test_resend_request_sent_on_gap():
    w = DummyWriter()
    s = FixSession("SND", "TGT", w)
    # set inbound seq to 1
    s.in_seq = 1
    # create incoming message with seq_num 5
    m = FIXMessage(MsgType.HEARTBEAT)
    raw = m.serialize("SND", "TGT", seq_num=5)
    # feed data
    s.feed_data(raw)
    # allow async tasks (resend request) to run
    loop = asyncio.get_event_loop()
    loop.run_until_complete(asyncio.sleep(0.05))
    # writer should contain a ResendRequest (35=2)
    assert b"35=2" in w._buf
