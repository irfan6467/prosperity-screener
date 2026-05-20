from __future__ import annotations

import json
import time

from core.config import REDIS_URL

try:
    import redis
except Exception:
    redis = None

_MEMORY: dict[str, list[dict]] = {}


class TickBuffer:
    def __init__(self, redis_url: str | None = None):
        self.redis_url = redis_url if redis_url is not None else REDIS_URL
        self.client = redis.from_url(self.redis_url, decode_responses=True) if redis and self.redis_url else None

    def push_tick(self, symbol: str, tick: dict) -> None:
        payload = json.dumps(tick, default=str)
        key = f"TICKS:{symbol}"
        if self.client:
            self.client.xadd(key, {"tick": payload}, maxlen=5000, approximate=True)
            self.client.expire(key, 86400)
            return
        _MEMORY.setdefault(symbol, []).append({"id": str(time.time()), "tick": tick})
        _MEMORY[symbol] = _MEMORY[symbol][-5000:]

    def read_latest(self, symbol: str) -> dict:
        items = self.read_since(symbol, 1)
        return items[-1] if items else {}

    def read_since(self, symbol: str, count: int) -> list[dict]:
        key = f"TICKS:{symbol}"
        if self.client:
            rows = self.client.xrevrange(key, count=count)
            return [json.loads(fields["tick"]) for _, fields in reversed(rows)]
        return [item["tick"] for item in _MEMORY.get(symbol, [])[-count:]]
