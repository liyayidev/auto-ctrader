from __future__ import annotations

import json
import os
from typing import Dict, Optional


class MessageStore:
    """Simple file-backed store for sent messages and sequence numbers."""

    def __init__(self, path: str | None = None):
        self.path = path or os.path.join(os.path.dirname(__file__), "message_store.json")
        self._data: Dict = {"sent": {}, "last_out_seq": 0, "last_in_seq": 0}
        self._load()

    def _load(self) -> None:
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    self._data = json.load(f)
            except Exception:
                self._data = {"sent": {}, "last_out_seq": 0, "last_in_seq": 0}

    def _save(self) -> None:
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self._data, f)
        os.replace(tmp, self.path)

    def store_sent(self, seq: int, raw: bytes) -> None:
        # store as base64-safe string
        self._data.setdefault("sent", {})[str(seq)] = raw.decode("latin1")
        self._data["last_out_seq"] = max(self._data.get("last_out_seq", 0), seq)
        self._save()

    def get_sent(self, seq: int) -> Optional[bytes]:
        s = self._data.get("sent", {}).get(str(seq))
        return s.encode("latin1") if s is not None else None

    def set_last_in(self, seq: int) -> None:
        self._data["last_in_seq"] = max(self._data.get("last_in_seq", 0), seq)
        self._save()

    def get_last_out(self) -> int:
        return int(self._data.get("last_out_seq", 0))

    def get_last_in(self) -> int:
        return int(self._data.get("last_in_seq", 0))
