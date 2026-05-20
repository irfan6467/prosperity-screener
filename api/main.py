from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from api.routers import orders, perplexity, screener, vault
from api.ws_manager import ticks_manager
from core.config import FRONTEND_URL, SHOONYA_TOKEN, SHOONYA_USER, TRADE_MODE
from core.shoonya_client import ShoonyaClient
from data.eod_downloader import load_universe
from regime.nifty_checker import RegimeChecker
from risk.kill_switch import KillSwitch


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = ShoonyaClient()
    if TRADE_MODE == "live":
        client.login(SHOONYA_USER, SHOONYA_TOKEN)
        try:
            client.subscribe_ticks(load_universe(), lambda tick: None)
        except Exception:
            pass
    yield
    client.logout()


app = FastAPI(lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", FRONTEND_URL], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(screener.router)
app.include_router(vault.router)
app.include_router(orders.router)
app.include_router(perplexity.router)


@app.websocket("/ws/ticks")
async def ws_ticks(ws: WebSocket):
    await ticks_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    finally:
        await ticks_manager.disconnect(ws)


@app.get("/health")
def health():
    return {"status": "ok", "regime": RegimeChecker().get_regime(), "kill_active": KillSwitch().is_active(), "trade_mode": TRADE_MODE, "timestamp": datetime.utcnow().isoformat()}
