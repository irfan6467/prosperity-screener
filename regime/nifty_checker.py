from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta

from core.shoonya_client import ShoonyaClient


class RegimeChecker:
    _cache_regime = "NEUTRAL"
    _cache_pct = 0.0
    _cache_until = datetime.min

    def __init__(self, client: ShoonyaClient | None = None):
        self.client = client or ShoonyaClient()

    def get_nifty_pct(self) -> float:
        api = self.client.api
        quote = api.get_quotes(exchange="NSE", token="26000") if api else {}
        last = float(quote.get("lp", quote.get("ltp", 0)) or 0)
        prev = float(quote.get("c", quote.get("prev_close", last)) or last or 1)
        return ((last / prev) - 1) * 100 if prev else 0.0

    def get_regime(self) -> str:
        now = datetime.utcnow()
        if now < self._cache_until:
            return self._cache_regime
        pct = self.get_nifty_pct()
        if pct > 1.5:
            regime = "MOMENTUM"
        elif pct < -0.5:
            regime = "DEFENSIVE"
        else:
            regime = "NEUTRAL"
        RegimeChecker._cache_pct = pct
        RegimeChecker._cache_regime = regime
        RegimeChecker._cache_until = now + timedelta(minutes=5)
        return regime

    def publish_regime(self, redis_client) -> None:
        regime = self.get_regime()
        if redis_client:
            redis_client.setex("REGIME", 300, json.dumps({"regime": regime, "nifty_pct": self._cache_pct}))
        threading.Timer(300, self.publish_regime, args=(redis_client,)).start()
