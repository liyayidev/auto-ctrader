# cTrader FIX Trading

Overview
--------
`ctrader_fix_trading` is a production-oriented Python package that implements a full FIX 4.4 client tailored for cTrader order execution. It provides:
- A lightweight FIX protocol implementation (message builder, parser, session management).
- Asyncio-based non-blocking TCP/SSL transport with reconnection and persistence.
- Order lifecycle management, position tracking, and execution handling.
- A file-backed message store for session persistence and resend support.
- Structured logging support and test harnesses including a mock FIX server.

This project is intended as a foundation for building robust automated trading systems that interact with cTrader's FIX API (use Trade credentials for order execution).

Installation
------------
From source (development):

```bash
git clone <repo>
cd ctrader_fix_trading
python -m pip install -r requirements.txt
python setup.py develop
```

To publish to PyPI
------------------
1. Update `setup.py` metadata (version, description, classifiers).
2. Build distributions:

```bash
python -m pip install --upgrade build twine
python -m build
```

3. Upload to PyPI (test first):

```bash
python -m twine upload --repository testpypi dist/*
# after testing, upload to pypi.org
python -m twine upload dist/*
```

Usage (High level)
-------------------
The package exposes a `CTraderClient` that orchestrates connection, session management, order management, and risk checks.

Example: place a market order (async):

```python
from ctrader_fix_trading.src.client import CTraderClient
from ctrader_fix_trading.src.core.fix_protocol import OrderSide

client = CTraderClient()
await client.connect()
order = await client.place_market_order(symbol=1000, side=OrderSide.BUY, quantity=0.01)
await client.close()
```

Architecture & Data Flow
------------------------

- Transport Layer (`src/connection`): manages TCP/SSL connections using asyncio, reads raw bytes and forwards them to the session.
- FIX Core (`src/core`): constructs and parses FIX messages, enforces message formatting (BodyLength/CheckSum), and provides builders for common types (Logon, NewOrderSingle, ResendRequest).
- Session (`src/core/session.py`): maintains inbound/outbound sequence numbers, sends Logon/Logout, handles gap detection and resend requests, and queues outbound messages. Sent messages are recorded in `MessageStore` for persistence.
- Message Store (`src/connection/message_store.py`): a simple file-backed store for sent messages and last sequence numbers to enable session resumption after restart.
- Trading (`src/trading`): `OrderManager` tracks order state machine and emits callbacks; `ExecutionHandler` maps ExecutionReports to position updates; `PositionTracker` maintains P&L and exposures.
- Risk (`src/risk`): pre-trade checks and symbol-specific limits.

Sequence diagram (simplified):

1. Client starts and Transport opens TCP/SSL to broker.
2. Session sends Logon -> Broker responds with Logon/Acknowledgement.
3. Client places order via `OrderManager` -> `MessageBuilder` creates NewOrderSingle -> Transport sends bytes.
4. Broker sends ExecutionReport(s) -> Parser -> Session -> ExecutionHandler -> OrderManager/PositionTracker.
5. If parser detects a gap, Session issues ResendRequest; broker resends and client replays stored messages.

Real-world usage
----------------
The `examples/real_world_bot.py` demonstrates a realistic workflow combining market-data streaming and trade execution. It:

- Connects to a market data feed (streaming quotes).
- Subscribes to symbol ticks and computes simple signals.
- Uses `CTraderClient` to place market and limit orders when signals trigger.
- Persists sent messages and resumes session after restart using `MessageStore`.

Deployment & Operations
-----------------------
- Use Dockerfile to containerize the app. Example Dockerfile is provided.
- Secrets (FIX credentials) should be injected via environment variables or a secrets manager — never commit them to repo.
- Configure health checks: call `GET /health` endpoint (not included) or run a monitoring script to validate connectivity and heartbeat.
- Enable structured JSON logging in production via `config/settings.yaml`.

Testing
-------
- Unit tests are under `tests/` (use `pytest` and `pytest-asyncio`).
- Integration tests include a mock FIX server and a mock price server to validate end-to-end flows.

Limitations & Next steps
------------------------
- This implementation is a scaffold and requires production hardening: robust message store (DB-backed), secure credential storage, rate-limiting, and complete coverage of FIX message types.
- Implement broker-specific tag handling and full compliance with cTrader documentation.

Support
-------
For issues, raise an issue in the repository with logs and reproduction steps.

