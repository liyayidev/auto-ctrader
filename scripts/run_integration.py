import sys
import os

HERE = os.path.dirname(os.path.dirname(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ctrader_fix_trading.tests.test_integration import integration_flow
import asyncio


if __name__ == "__main__":
    print("Running integration flow...")
    asyncio.run(integration_flow())
    print("Integration flow completed")
