from __future__ import annotations

import pandas as pd

from risk.kill_criteria import KillCriteria
from risk.position_sizer import PositionSizer, RejectSignal


class SignalRanker:
    def __init__(self):
        self.criteria = KillCriteria()
        self.sizer = PositionSizer()

    def rank(self, signals_df, regime) -> pd.DataFrame:
        if signals_df is None or signals_df.empty:
            return pd.DataFrame()
        rows = []
        for _, row in signals_df.iterrows():
            data = row.to_dict()
            ok, reason = self.criteria.validate(data)
            data["KILL_REASON"] = reason
            if not ok:
                continue
            conviction = int(data.get("conviction", data.get("CONVICTION", 1)))
            vol_ratio = float(data.get("vol_ratio", data.get("VOL_RATIO", 0)))
            close = float(data.get("close", data.get("price", 0)))
            if conviction >= 2 and vol_ratio > 3:
                tier = "TIER_1"
            elif conviction >= 2:
                tier = "TIER_2"
            elif conviction == 1 and vol_ratio > 3:
                tier = "TIER_3"
            else:
                tier = "TIER_4"
            try:
                sizing = self.sizer.calculate(conviction, vol_ratio, close)
            except RejectSignal as exc:
                data["KILL_REASON"] = str(exc)
                continue
            data.update(sizing)
            data["tier"] = tier
            data["TIER"] = tier
            data["regime"] = regime
            data["price"] = close
            data["sl"] = sizing["sl_price"]
            data["target"] = sizing["target_price"]
            rows.append(data)
        out = pd.DataFrame(rows)
        if out.empty:
            return out
        order = {"TIER_1": 1, "TIER_2": 2, "TIER_3": 3, "TIER_4": 4}
        out["_tier_order"] = out["tier"].map(order)
        return out.sort_values(["_tier_order", "vol_ratio"], ascending=[True, False]).drop(columns=["_tier_order"]).head(5)
