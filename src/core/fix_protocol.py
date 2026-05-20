from __future__ import annotations

from enum import Enum
from dataclasses import dataclass


# Common FIX 4.4 tags (subset)
class Tag:
    BeginString = 8
    BodyLength = 9
    MsgType = 35
    MsgSeqNum = 34
    SenderCompID = 49
    TargetCompID = 56
    SendingTime = 52
    CheckSum = 10
    BeginSeqNo = 7
    EndSeqNo = 16
    PossDupFlag = 43
    OrigSendingTime = 122
    GapFillFlag = 123
    # Common application tags
    ClOrdID = 11
    Symbol = 55
    Side = 54
    OrderQty = 38
    OrdType = 40
    Price = 44
    TimeInForce = 59
    HandlInst = 21
    ExecType = 150
    OrdStatus = 39
    LastQty = 32
    LastPx = 31
    CumQty = 14
    AvgPx = 6
    Text = 58
    # cTrader-specific example tag
    RequestID = 1003


class MsgType(Enum):
    LOGON = "A"
    HEARTBEAT = "0"
    TEST_REQUEST = "1"
    RESEND_REQUEST = "2"
    REJECT = "3"
    SEQUENCE_RESET = "4"
    LOGOUT = "5"
    NEW_ORDER_SINGLE = "D"
    ORDER_CANCEL_REQUEST = "F"
    ORDER_CANCEL_REPLACE_REQUEST = "G"
    EXECUTION_REPORT = "8"


class OrderSide(Enum):
    BUY = "1"
    SELL = "2"


class OrderType(Enum):
    MARKET = "1"
    LIMIT = "2"
    STOP = "3"


class TimeInForce(Enum):
    DAY = "0"
    GTC = "1"
    IOC = "3"
    FOK = "4"


class ExecType(Enum):
    NEW = "0"
    PARTIAL_FILL = "1"
    FILL = "2"
    CANCELED = "4"
    REPLACED = "5"
    REJECTED = "8"


class OrdStatus(Enum):
    NEW = "0"
    PARTIALLY_FILLED = "1"
    FILLED = "2"
    CANCELED = "4"
    REJECTED = "8"


@dataclass
class FieldSpec:
    tag: int
    required: bool = False
    type: type = str


REQUIRED_FIELDS = {
    MsgType.LOGON: [FieldSpec(Tag.SenderCompID, True), FieldSpec(Tag.TargetCompID, True)],
    MsgType.NEW_ORDER_SINGLE: [
        FieldSpec(Tag.ClOrdID, True),
        FieldSpec(Tag.Symbol, True),
        FieldSpec(Tag.Side, True),
        FieldSpec(Tag.OrderQty, True),
        FieldSpec(Tag.OrdType, True),
    ],
}
