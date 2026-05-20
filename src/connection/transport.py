from __future__ import annotations

import asyncio
import ssl
from typing import Optional
from ..core.session import FixSession
from .message_store import MessageStore
from .reconnection import ReconnectionManager, CircuitOpen


class Transport:
    def __init__(self, host: str, port: int, use_ssl: bool = True):
        self.host = host
        self.port = port
        self.use_ssl = use_ssl
        self.reader: Optional[asyncio.StreamReader] = None
        self.writer: Optional[asyncio.StreamWriter] = None
        self.session: Optional[FixSession] = None
        self._store = MessageStore()
        self._reconnector: Optional[ReconnectionManager] = None

    async def connect(self, sender: str, target: str, ssl_context: Optional[ssl.SSLContext] = None, username: str | None = None, password: str | None = None, header_fields: dict[int, str] | None = None) -> FixSession:
        if self.use_ssl:
            ssl_context = ssl_context or ssl.create_default_context()
        # require host when using ssl
        if ssl_context is not None and not self.host:
            raise ValueError("SSL is enabled but no host was provided. Set the host parameter or CTRADER_HOST environment variable.")
        # when using SSL, pass server_hostname for SNI
        server_hostname = self.host if ssl_context is not None else None
        self.reader, self.writer = await asyncio.open_connection(self.host, self.port, ssl=ssl_context, server_hostname=server_hostname)
        self.session = FixSession(sender, target, self.writer, username=username, password=password, header_fields=header_fields)
        # attach persistent store to session so it can persist sent messages
        try:
            self.session._store = self._store
        except Exception:
            pass
        # recover last sequences
        last_out = self._store.get_last_out()
        if last_out:
            self.session.out_seq = last_out + 1

        # spawn reader loop
        asyncio.create_task(self._reader_loop())
        await self.session.start()
        return self.session

    async def _reader_loop(self) -> None:
        assert self.reader is not None
        while True:
            data = await self.reader.read(4096)
            if not data:
                break
            if self.session:
                self.session.feed_data(data)
                # update last inbound seq if present
                # parser updated session.in_seq internally
                # persist
                try:
                    self._store.set_last_in(self.session.in_seq - 1)
                except Exception:
                    pass

    async def close(self) -> None:
        if self.writer:
            self.writer.close()
            try:
                await self.writer.wait_closed()
            except Exception:
                pass

    def start_reconnect(self, sender: str, target: str) -> None:
        async def _connect_cb():
            await self.connect(sender, target)

        self._reconnector = ReconnectionManager(_connect_cb)
        asyncio.create_task(self._reconnector.run())

    def stop_reconnect(self) -> None:
        if self._reconnector:
            self._reconnector.stop()
