from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from orders.order_router import OrderBlocked, OrderRouter
from risk.kill_switch import KillSwitch
from risk.position_sizer import PositionSizer, RejectSignal
from risk.time_gate import TimeGate


def test_kill_switch_triggers_at_minus_176():
    ks = KillSwitch()
    ks.reset()
    ks.update_pnl(-176, 0)
    assert ks.is_active()
    ks.reset()


def test_position_sizer_rejects_low_vol():
    with pytest.raises(RejectSignal):
        PositionSizer().calculate(conviction=1, vol_ratio=1.2, price=100)


def test_time_gate_blocks_0915_and_1500(monkeypatch):
    ist = ZoneInfo("Asia/Kolkata")
    monkeypatch.setattr(TimeGate, "now", staticmethod(lambda: datetime(2026, 5, 20, 9, 15, tzinfo=ist)))
    assert not TimeGate.can_enter()
    monkeypatch.setattr(TimeGate, "now", staticmethod(lambda: datetime(2026, 5, 20, 15, 0, tzinfo=ist)))
    assert not TimeGate.can_enter()


def test_order_router_blocks_on_active_kill(monkeypatch):
    KillSwitch().reset()
    KillSwitch().update_pnl(-176, 0)
    monkeypatch.setattr(TimeGate, "can_enter", staticmethod(lambda: True))
    with pytest.raises(OrderBlocked, match="KILL_SWITCH_ACTIVE"):
        OrderRouter().route("ABC", 1, 100.0, "B")
    KillSwitch().reset()


def test_order_router_blocks_price_zero(monkeypatch):
    KillSwitch().reset()
    monkeypatch.setattr(TimeGate, "can_enter", staticmethod(lambda: True))
    with pytest.raises(OrderBlocked, match="NO_MARKET_ORDERS"):
        OrderRouter().route("ABC", 1, 0, "B")
