from __future__ import annotations

import csv
import threading
from datetime import datetime
from pathlib import Path

from core.config import DAILY_KILL_LIMIT

ROOT = Path(__file__).resolve().parents[1]


class KillSwitch:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init()
        return cls._instance

    def _init(self):
        self.lock = threading.Lock()
        self.realized = 0.0
        self.unrealized = 0.0
        self.active = False

    def update_pnl(self, realized, unrealized) -> None:
        with self.lock:
            self.realized = float(realized)
            self.unrealized = float(unrealized)
            if self.realized + self.unrealized <= -abs(DAILY_KILL_LIMIT) and not self.active:
                self.active = True
                path = ROOT / "ghost" / "kill_log.csv"
                path.parent.mkdir(parents=True, exist_ok=True)
                new = not path.exists()
                with path.open("a", newline="") as fh:
                    writer = csv.writer(fh)
                    if new:
                        writer.writerow(["timestamp", "realized", "unrealized", "total_pnl"])
                    writer.writerow([datetime.utcnow().isoformat(), self.realized, self.unrealized, self.realized + self.unrealized])

    def is_active(self) -> bool:
        return self.active

    def reset(self) -> None:
        with self.lock:
            self.realized = 0.0
            self.unrealized = 0.0
            self.active = False
