from ctrader_fix_trading.src.core.fix_protocol import MsgType, OrderSide


def test_enums():
    assert MsgType.LOGON.value == "A"
    assert OrderSide.BUY.value == "1"
