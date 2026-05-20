from __future__ import annotations

import asyncio
from enum import Enum
from typing import Callable, Optional
from .fix_protocol import MsgType
from .message_builder import build_logon
from .message_parser import FIXParser, FIXMessageObj


class SessionState(Enum):
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    LOGGING_IN = "LOGGING_IN"
    ACTIVE = "ACTIVE"
    LOGGING_OUT = "LOGGING_OUT"


class FixSession:
    def __init__(self, sender: str, target: str, transport_writer: asyncio.StreamWriter, username: str | None = None, password: str | None = None, header_fields: dict[int, str] | None = None):
        self.sender = sender
        self.target = target
        self.writer = transport_writer
        self.state = SessionState.DISCONNECTED
        self.in_seq = 1
        self.out_seq = 1
        self.parser = FIXParser()
        self._recv_task: Optional[asyncio.Task] = None
        self.on_message: Optional[Callable[[FIXMessageObj], None]] = None
        # store sent raw messages for possible resend (seq -> bytes)
        self._sent_messages: dict[int, bytes] = {}
        # queue for outbound messages when disconnected
        self._outbound_queue: asyncio.Queue[bytes] = asyncio.Queue()
        self.username = username
        self.password = password
        self.header_fields = header_fields or {}
        self._store = None

    async def start(self) -> None:
        self.state = SessionState.CONNECTING
        await self._send_logon()
        self.state = SessionState.ACTIVE

    async def _send_logon(self) -> None:
        self.state = SessionState.LOGGING_IN
        msg = build_logon(self.sender, self.target, seq_num=self.out_seq, username=self.username, password=self.password, header_fields=self.header_fields)
        self.writer.write(msg)
        await self.writer.drain()
        self.out_seq += 1

    def feed_data(self, data: bytes) -> None:
        msgs = self.parser.feed_data(data)
        for m in msgs:
            # sequence handling: check MsgSeqNum
            try:
                incoming_seq = int(m.fields.get(34, 0))
            except Exception:
                incoming_seq = 0

            if incoming_seq and incoming_seq > self.in_seq:
                # gap detected, request resend
                from .message_builder import build_resend_request

                rr = build_resend_request(self.in_seq, incoming_seq - 1, sender=self.sender, target=self.target)
                asyncio.create_task(self.send_raw(rr))
            self.in_seq = max(self.in_seq, incoming_seq + 1)

            if self.on_message:
                self.on_message(m)

    async def send_raw(self, data: bytes) -> None:
        # Attach sequence number to outgoing message by prepending header if necessary
        # We assume data already contains proper header; store by out_seq for resend
        seq = self.out_seq
        self._sent_messages[seq] = data
        # persist if store available
        try:
            if getattr(self, "_store", None) is not None:
                self._store.store_sent(seq, data)
        except Exception:
            pass
        self.writer.write(data)
        await self.writer.drain()
        self.out_seq += 1

    async def resend_range(self, begin: int, end: int) -> None:
        # Resend stored messages in range [begin, end]
        for seq in range(begin, end + 1):
            raw = self._sent_messages.get(seq)
            if raw:
                # mark PossDupFlag=Y when resending (simple approach: append tag 43=Y)
                if raw.endswith(b"\x01"):
                    raw = raw[:-1] + b"43=Y\x01"
                await self.send_raw(raw)

    async def logout(self) -> None:
        self.state = SessionState.LOGGING_OUT
        # send logout message
        # TODO: build logout
        await asyncio.sleep(0)
