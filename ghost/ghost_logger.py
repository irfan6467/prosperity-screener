from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PORTFOLIO = ROOT / "ghost" / "ghost_portfolio.csv"


class GhostLogger:
    def log_signal(self, symbol, engine_id, entry_price, sl, target, regime, traded: bool) -> None:
        PORTFOLIO.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "date": date.today().isoformat(),
            "symbol": symbol,
            "engine": engine_id,
            "regime": regime,
            "entry": entry_price,
            "sl": sl,
            "target": target,
            "traded": traded,
            "outcome_pct": "",
            "alpha": "",
            "timestamp": datetime.utcnow().isoformat(),
        }
        df = pd.DataFrame([row])
        df.to_csv(PORTFOLIO, mode="a", index=False, header=not PORTFOLIO.exists())

    def update_eod(self, symbol, eod_price) -> None:
        if not PORTFOLIO.exists():
            return
        df = pd.read_csv(PORTFOLIO)
        mask = df["symbol"].astype(str).eq(str(symbol)) & df["outcome_pct"].isna()
        df.loc[mask, "outcome_pct"] = ((float(eod_price) / df.loc[mask, "entry"].astype(float)) - 1) * 100
        df.to_csv(PORTFOLIO, index=False)

    def compute_alpha(self) -> pd.DataFrame:
        if not PORTFOLIO.exists():
            return pd.DataFrame(columns=["date", "symbol", "engine", "regime", "entry", "sl", "target", "traded", "outcome_pct", "alpha"])
        df = pd.read_csv(PORTFOLIO)
        df["ghost_pct"] = pd.to_numeric(df["outcome_pct"], errors="coerce").fillna(0)
        df["traded_pct"] = df["ghost_pct"].where(df["traded"].astype(str).str.lower().eq("true"), 0)
        df["alpha"] = df["ghost_pct"] - df["traded_pct"]
        return df[["date", "symbol", "engine", "regime", "entry", "sl", "target", "traded", "outcome_pct", "alpha"]]
