from __future__ import annotations

from core.config import BTST_CAP, BTST_VAULT_THRESHOLD, TRADE_MODE, VAULT_NAV
from core.shoonya_client import ShoonyaClient
from orders.paper_trade import PaperTradeEngine
from risk.kill_switch import KillSwitch
from risk.time_gate import TimeGate


class OrderBlocked(Exception):
    pass


class OrderRouter:
    def __init__(self):
        self.mode = TRADE_MODE or "paper"
        self.paper = PaperTradeEngine()
        self.live = ShoonyaClient()

    def route(self, symbol, qty, price, side) -> dict:
        if KillSwitch().is_active():
            raise OrderBlocked("KILL_SWITCH_ACTIVE")
        if not TimeGate.can_enter():
            raise OrderBlocked("OUTSIDE_ENTRY_WINDOW")
        if not isinstance(price, (int, float)) or float(price) <= 0:
            raise OrderBlocked("NO_MARKET_ORDERS")
        notional = int(qty) * float(price)
        btst_cap = BTST_CAP if VAULT_NAV < BTST_VAULT_THRESHOLD else VAULT_NAV
        if side == "B" and TimeGate.get_session() != "EOD" and notional > btst_cap:
            raise OrderBlocked("BTST_CAP_EXCEEDED")
        if self.mode == "live":
            return self.live.place_limit_order(symbol, int(qty), float(price), side)
        return self.paper.place(symbol, int(qty), float(price), side)
