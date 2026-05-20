from __future__ import annotations

import asyncio
import random
from typing import Callable


class CircuitOpen(Exception):
    pass


class ReconnectionManager:
    def __init__(self, connect_cb: Callable[[], asyncio.Future], max_backoff: int = 60, max_retries: int = 10, circuit_threshold: int = 5, circuit_duration: int = 30):
        self.connect_cb = connect_cb
        self.max_backoff = max_backoff
        self.max_retries = max_retries
        self._stopped = False
        self._failures = 0
        self.circuit_threshold = circuit_threshold
        self.circuit_duration = circuit_duration
        self._circuit_open_until: float | None = None

    async def run(self) -> None:
        attempt = 0
        while not self._stopped and attempt < self.max_retries:
            # circuit breaker check
            if self._circuit_open_until and self._circuit_open_until > asyncio.get_event_loop().time():
                raise CircuitOpen("Circuit is open due to repeated failures")

            try:
                await self.connect_cb()
                self._failures = 0
                return
            except Exception:
                attempt += 1
                self._failures += 1
                backoff = min(self.max_backoff, 2 ** attempt)
                jitter = random.uniform(0, backoff * 0.1)
                wait = backoff + jitter
                if self._failures >= self.circuit_threshold:
                    self._circuit_open_until = asyncio.get_event_loop().time() + self.circuit_duration
                await asyncio.sleep(wait)

    def stop(self) -> None:
        self._stopped = True
