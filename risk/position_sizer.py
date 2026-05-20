from __future__ import annotations

from math import floor

from core.config import VAULT_NAV


class RejectSignal(Exception):
    pass


class PositionSizer:
    def __init__(self, vault_nav: float = VAULT_NAV):
        self.vault_nav = float(vault_nav)

    def calculate(self, conviction: int, vol_ratio: float, price: float) -> dict:
        conviction = int(conviction)
        vol_ratio = float(vol_ratio)
        price = float(price)
        if conviction >= 2 and vol_ratio > 3:
            capital_pct, stop_pct = 0.40, 0.050
        elif conviction >= 2 and 1.5 <= vol_ratio <= 3:
            capital_pct, stop_pct = 0.25, 0.045
        elif conviction == 1 and vol_ratio > 3:
            capital_pct, stop_pct = 0.20, 0.040
        elif conviction == 1 and 1.5 <= vol_ratio <= 3:
            capital_pct, stop_pct = 0.15, 0.035
        elif conviction == 1 and vol_ratio < 1.5:
            raise RejectSignal("vol_too_low")
        else:
            capital_pct, stop_pct = 0.10, 0.035
        notional = self.vault_nav * capital_pct
        qty = floor(notional / price)
        sl_price = price * (1 - stop_pct)
        target_price = price + (price - sl_price) * 2
        return {"qty": qty, "capital_pct": capital_pct, "stop_pct": stop_pct, "notional": notional, "sl_price": sl_price, "target_price": target_price}
