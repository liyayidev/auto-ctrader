from __future__ import annotations

import os
from typing import Any

try:
    import yaml  # type: ignore
except Exception:
    yaml = None


class ConfigManager:
    def __init__(self, path: str | None = None):
        self.path = path or os.path.join(os.path.dirname(__file__), "settings.yaml")
        self._data: dict[str, Any] = {}
        self.load()

    def load(self) -> None:
        if yaml is None:
            # YAML not available in runtime (test runner); fall back to empty config
            self._data = {}
            return
        with open(self.path, "r", encoding="utf-8") as f:
            self._data = yaml.safe_load(f) or {}
        self._apply_env_overrides()

    def _apply_env_overrides(self) -> None:
        # Simple env override: replace keys with UPPERCASE env vars
        for section, vals in list(self._data.items()):
            if isinstance(vals, dict):
                for k in vals:
                    env_key = f"{section.upper()}_{k.upper()}"
                    if env_key in os.environ:
                        vals[k] = os.environ[env_key]

    def get(self, path: str, default: Any = None) -> Any:
        parts = path.split(".")
        cur = self._data
        for p in parts:
            if not isinstance(cur, dict) or p not in cur:
                return default
            cur = cur[p]
        return cur


config = ConfigManager()
