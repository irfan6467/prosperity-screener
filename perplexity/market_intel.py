from __future__ import annotations

import json
from datetime import datetime

from data.tick_buffer import TickBuffer
from perplexity.connector import PerplexityConnector


class MarketIntel:
    def __init__(self, connector: PerplexityConnector | None = None):
        self.connector = connector or PerplexityConnector()
        self.redis = TickBuffer().client

    async def get_signal_context(self, symbol, engine_id, regime) -> dict:
        stamp = datetime.utcnow().strftime("%Y-%m-%d-%H")
        key = f"PERP:{symbol}:{stamp}"
        if self.redis:
            cached = self.redis.get(key)
            if cached:
                data = json.loads(cached)
                data["cached"] = True
                return data
        prompt = (
            f"NSE India {symbol}. Engine {engine_id} fired. Regime {regime}. "
            "3 bullets: (1)news 48h (2)sector sentiment (3)risk event 48h. 100 words max."
        )
        summary = await self.connector.query(prompt)
        data = {"symbol": symbol, "summary": summary, "cached": False, "timestamp": datetime.utcnow().isoformat()}
        if self.redis:
            self.redis.setex(key, 1800, json.dumps(data))
        return data

    async def get_regime_macro(self, nifty_pct) -> dict:
        prompt = f"Nifty {nifty_pct}% India today. Top 3 macro: RBI FII USDINR crude. 50 words."
        summary = await self.connector.query(prompt)
        return {"symbol": "NIFTY", "summary": summary, "cached": False, "timestamp": datetime.utcnow().isoformat()}
