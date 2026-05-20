from __future__ import annotations

from typing import Dict, Optional
from dataclasses import dataclass
from .fix_protocol import MsgType, Tag

SOH = "\x01"


class FIXParseError(Exception):
    pass


@dataclass
class FIXMessageObj:
    msg_type: str
    fields: Dict[int, str]


class FIXParser:
    def __init__(self):
        self._buffer = b""

    def feed_data(self, data: bytes) -> list[FIXMessageObj]:
        self._buffer += data
        messages = []
        while True:
            try:
                result = self._extract_one(self._buffer)
            except FIXParseError:
                break
            if not result:
                break
            msg, rest = result
            messages.append(msg)
            self._buffer = rest
        return messages

    def _extract_one(self, data: bytes) -> tuple[Optional[FIXMessageObj], bytes]:
        s = data.decode("ascii", errors="ignore")
        # find start of FIX message
        start = s.find("8=FIX")
        if start == -1:
            # discard leading garbage
            return None
        s = s[start:]
        if "10=" not in s:
            # incomplete
            raise FIXParseError("Incomplete message: no checksum yet")
        idx = s.find("10=")
        end_idx = s.find(SOH, idx)
        if end_idx == -1:
            raise FIXParseError("Incomplete checksum field")
        raw = s[: end_idx + 1]
        rest = s[end_idx + 1 :]
        # validate checksum
        try:
            chk_field = raw[raw.rfind("10=") + 3 : raw.rfind(SOH)]
            chk = int(chk_field)
        except Exception as e:
            raise FIXParseError("Invalid checksum field") from e

        calc = sum(ord(c) for c in raw[:- (len(f"10={chk:03d}") + 1)]) % 256
        if calc != chk:
            raise FIXParseError(f"Checksum mismatch: {calc} != {chk}")

        # parse fields
        parts = raw.split(SOH)
        fields = {}
        msg_type = None
        for part in parts:
            if not part:
                continue
            if "=" not in part:
                continue
            k, v = part.split("=", 1)
            try:
                tag = int(k)
            except ValueError:
                continue
            fields[tag] = v
            if tag == Tag.MsgType:
                msg_type = v

        return FIXMessageObj(msg_type=msg_type or "", fields=fields), rest.encode("ascii")
