from __future__ import annotations

from fastapi import APIRouter

from perplexity.market_intel import MarketIntel

router = APIRouter(prefix="/perplexity")


@router.get("/signal/{symbol}")
async def signal(symbol: str, engine: str = "E6", regime: str = "MOMENTUM"):
    return await MarketIntel().get_signal_context(symbol, engine, regime)


@router.get("/macro")
async def macro(nifty_pct: float = 1.2):
    return await MarketIntel().get_regime_macro(nifty_pct)
