from __future__ import annotations

import logging

try:
    import structlog

    def configure_logging(level: str = "INFO", json: bool = True) -> None:
        logging.basicConfig(format="%(message)s", level=getattr(logging, level))
        if json:
            structlog.configure(processors=[structlog.processors.JSONRenderer()])
        else:
            structlog.configure(processors=[structlog.processors.KeyValueRenderer()])
except Exception:
    def configure_logging(level: str = "INFO", json: bool = True) -> None:
        # structlog not installed in this environment; fall back to stdlib logging
        logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=getattr(logging, level))
