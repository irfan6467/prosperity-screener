from __future__ import annotations

from datetime import datetime
from pathlib import Path
from uuid import uuid4

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "ghost" / "paper_trades.csv"


class PaperTradeEngine:
    def place(self, symbol, qty, price, side) -> dict:
        LEDGER.parent.mkdir(parents=True, exist_ok=True)
        order = {
            "order_id": uuid4().hex,
            "time": datetime.utcnow().isoformat(),
            "symbol": symbol,
            "side": side,
            "qty": int(qty),
            "price": float(price),
            "status": "OPEN",
            "fill_price": "",
            "pnl": 0.0,
        }
        pd.DataFrame([order]).to_csv(LEDGER, mode="a", index=False, header=not LEDGER.exists())
        return order

    def get_open_positions(self) -> list[dict]:
        if not LEDGER.exists():
            return []
        df = pd.read_csv(LEDGER)
        return df[df["status"].isin(["OPEN", "FILLED"])].to_dict("records")

    def mark_fill(self, order_id, fill_price) -> None:
        if not LEDGER.exists():
            return
        df = pd.read_csv(LEDGER)
        mask = df["order_id"].astype(str).eq(str(order_id))
        df.loc[mask, "status"] = "FILLED"
        df.loc[mask, "fill_price"] = float(fill_price)
        df.to_csv(LEDGER, index=False)

    def get_pnl(self) -> float:
        if not LEDGER.exists():
            return 0.0
        df = pd.read_csv(LEDGER)
        return float(pd.to_numeric(df.get("pnl", 0), errors="coerce").fillna(0).sum())
