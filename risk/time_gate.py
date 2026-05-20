from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")


class TimeGate:
    @staticmethod
    def now() -> datetime:
        return datetime.now(IST)

    @staticmethod
    def _weekday(now: datetime) -> bool:
        return now.weekday() < 5

    @staticmethod
    def can_enter() -> bool:
        now = TimeGate.now()
        t = now.time()
        return TimeGate._weekday(now) and (time(9, 30) <= t <= time(11, 30) or time(13, 30) <= t <= time(14, 45))

    @staticmethod
    def is_eod_window() -> bool:
        now = TimeGate.now()
        return TimeGate._weekday(now) and now.time() > time(15, 30)

    @staticmethod
    def is_market_open() -> bool:
        now = TimeGate.now()
        return TimeGate._weekday(now) and time(9, 15) <= now.time() <= time(15, 30)

    @staticmethod
    def get_session() -> str:
        now = TimeGate.now()
        t = now.time()
        if not TimeGate._weekday(now):
            return "CLOSED"
        if t < time(9, 15):
            return "PRE"
        if time(9, 30) <= t <= time(11, 30):
            return "PRIMARY"
        if time(11, 30) < t < time(13, 30):
            return "MID"
        if time(13, 30) <= t <= time(14, 45):
            return "SECONDARY"
        if time(14, 45) < t <= time(15, 30):
            return "CLOSE"
        if t > time(15, 30):
            return "EOD"
        return "CLOSED"

    @staticmethod
    def minutes_to_close() -> int:
        now = TimeGate.now()
        close = now.replace(hour=15, minute=30, second=0, microsecond=0)
        return max(0, int((close - now).total_seconds() // 60))
