from __future__ import annotations

import asyncio
import logging
import threading
import time

import httpx

from core.config import PERPLEXITY_API_KEY

log = logging.getLogger(__name__)


class PerplexityConnector:
    BASE_URL = "https://api.perplexity.ai/chat/completions"

    def __init__(self, model: str = "llama-3.1-sonar-small-128k-online", max_tokens: int = 150):
        self.model = model
        self.max_tokens = max_tokens
        self._sem = threading.Semaphore(18)
        self._reset_at = time.monotonic() + 60

    def _acquire(self) -> None:
        now = time.monotonic()
        if now >= self._reset_at:
            self._sem = threading.Semaphore(18)
            self._reset_at = now + 60
        self._sem.acquire()

    async def query(self, prompt: str) -> str | None:
        self._acquire()
        headers = {"Authorization": f"Bearer {PERPLEXITY_API_KEY}", "Content-Type": "application/json"}
        payload = {"model": self.model, "messages": [{"role": "user", "content": prompt}], "max_tokens": self.max_tokens}
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(self.BASE_URL, headers=headers, json=payload)
                if response.status_code == 429:
                    await asyncio.sleep(3)
                    response = await client.post(self.BASE_URL, headers=headers, json=payload)
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"]
        except Exception as exc:
            log.warning("perplexity_query_failed: %s", exc)
            return None
