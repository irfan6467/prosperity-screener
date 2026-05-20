from __future__ import annotations

import asyncio


class ConnectionManager:
    def __init__(self):
        self.active = set()
        self.lock = asyncio.Lock()

    async def connect(self, ws):
        await ws.accept()
        async with self.lock:
            self.active.add(ws)

    async def disconnect(self, ws):
        async with self.lock:
            self.active.discard(ws)

    async def broadcast(self, msg: dict):
        async with self.lock:
            targets = list(self.active)
        for ws in targets:
            try:
                await ws.send_json(msg)
            except Exception:
                await self.disconnect(ws)


signals_manager = ConnectionManager()
ticks_manager = ConnectionManager()
vault_manager = ConnectionManager()
