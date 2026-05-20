from __future__ import annotations

import asyncio
from typing import Callable, Optional


class HeartbeatManager:
    def __init__(self, interval: int = 30, send_heartbeat: Optional[Callable[[], None]] = None):
        self.interval = interval
        self.send_heartbeat = send_heartbeat
        self._task: Optional[asyncio.Task] = None

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        while True:
            await asyncio.sleep(self.interval)
            if self.send_heartbeat:
                await self.send_heartbeat()

    def stop(self) -> None:
        if self._task:
            self._task.cancel()
            self._task = None
