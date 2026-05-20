from __future__ import annotations

BLACKLIST = ["MIRCELECTR"]


class KillCriteria:
    def validate(self, signal: dict) -> tuple[bool, str]:
        close = float(signal.get("close", signal.get("price", 0)))
        open_ = float(signal.get("open", 0))
        high = float(signal.get("high", close))
        volume = float(signal.get("volume", 0))
        symbol = str(signal.get("symbol", signal.get("SYMBOL", ""))).upper()
        market_cap = float(signal.get("market_cap", 0))
        hilton = bool(signal.get("HILTON", signal.get("hilton", False)))
        if volume * close < 15_000_000:
            return False, "ILLIQUID"
        if not 20 <= close <= 1500:
            return False, "PRICE_ZONE"
        if symbol in BLACKLIST:
            return False, "BLACKLISTED"
        if close <= open_:
            return False, "RED_CANDLE"
        if hilton and close < high * 0.96:
            return False, "HILTON_TRAP"
        if market_cap > 30000:
            return False, "LARGE_CAP_PSU"
        return True, "APPROVED"
