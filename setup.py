from setuptools import setup, find_packages

setup(
    name="ctrader_fix_trading",
    version="0.1.0",
    description="cTrader FIX 4.4 automated trading system",
    packages=find_packages(where="."),
    package_dir={"": "."},
    install_requires=[
        "structlog>=22.0.0",
        "PyYAML>=6.0",
        "cryptography>=40.0",
        "pytest>=7.0",
        "pytest-asyncio>=0.20",
    ],
)
