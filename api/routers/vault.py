from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket

from api.ws_manager import vault_manager
from core.config import VAULT_NAV
from orders.paper_trade import PaperTradeEngine
from regime.nifty_checker import RegimeChecker
from risk.kill_switch import KillSwitch
from risk.time_gate import TimeGate

router = APIRouter(prefix="/vault")


def _status():
    pnl = PaperTradeEngine().get_pnl()
    return {"nav": VAULT_NAV, "daily_pnl": pnl, "kill_active": KillSwitch().is_active(), "regime": RegimeChecker().get_regime(), "session": TimeGate.get_session(), "minutes_to_close": TimeGate.minutes_to_close()}


@router.get("/status")
def status():
    return _status()


@router.get("/positions")
def positions():
    return PaperTradeEngine().get_open_positions()


@router.get("/pnl")
def pnl():
    value = PaperTradeEngine().get_pnl()
    return {"realized": value, "unrealized": 0.0, "total": value}


@router.websocket("/ws/vault")
async def ws_vault(ws: WebSocket):
    await vault_manager.connect(ws)
    try:
        while True:
            await vault_manager.broadcast(_status())
            await asyncio.sleep(5)
    finally:
        await vault_manager.disconnect(ws)
