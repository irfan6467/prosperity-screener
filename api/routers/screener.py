from __future__ import annotations

import json

import pandas as pd
from fastapi import APIRouter, WebSocket

from api.ws_manager import signals_manager
from data.ohlcv_fetcher import OHLCVFetcher
from screeners.registry import ENGINES, run_all
from data.eod_downloader import load_universe
from data.tick_buffer import TickBuffer

router = APIRouter(prefix="/screener")


@router.get("/run")
def run_screener(engines: str = "", regime: str = "NEUTRAL"):
    symbols = load_universe()
    if engines:
        frames = [ENGINES[e].run(symbols) for e in engines.split(",") if e in ENGINES]
        df = pd.concat([f for f in frames if not f.empty], ignore_index=True) if frames else pd.DataFrame()
    else:
        df = run_all(symbols, regime, is_eod=False)
    return df.to_dict("records")


@router.get("/engines")
def engines():
    return [{"id": k, "regime": e.REGIME, "hilton": e.HILTON, "eod_only": e.EOD_ONLY, "priority": e.PRIORITY} for k, e in ENGINES.items()]


@router.get("/signals/latest")
def latest():
    client = TickBuffer().client
    raw = client.get("SIGNALS:LATEST") if client else "[]"
    return json.loads(raw or "[]")


@router.get("/candles/{symbol}")
def candles(symbol: str):
    return OHLCVFetcher().fetch_history(symbol, interval="5").to_dict("records")


@router.websocket("/ws/signals")
async def ws_signals(ws: WebSocket):
    await signals_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    finally:
        await signals_manager.disconnect(ws)
