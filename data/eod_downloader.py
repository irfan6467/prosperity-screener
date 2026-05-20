from __future__ import annotations

from pathlib import Path

import pandas as pd

from core.symbol_master import download_symbol_master
from data.ohlcv_fetcher import OHLCVFetcher

ROOT = Path(__file__).resolve().parents[1]


def download_nse_eod(symbols: list[str]) -> dict[str, pd.DataFrame]:
    out: dict[str, pd.DataFrame] = {}
    target = ROOT / "data" / "eod"
    target.mkdir(parents=True, exist_ok=True)
    fetcher = OHLCVFetcher()
    for symbol in symbols:
        df = fetcher.fetch_history(symbol, interval="D", days=365)
        df.to_parquet(target / f"{symbol}.parquet", index=False)
        out[symbol] = df
    return out


def load_universe() -> list[str]:
    df = download_symbol_master("NSE")
    lower = {c.lower(): c for c in df.columns}
    symbol_col = lower.get("symbol") or lower.get("tradingsymbol") or df.columns[0]
    if {"market_cap", "price", "avg_volume"}.issubset(lower):
        df = df[
            df[lower["market_cap"]].between(200, 8000)
            & df[lower["price"]].between(20, 1500)
            & (df[lower["avg_volume"]] > 1_500_000)
        ]
    return df[symbol_col].astype(str).dropna().unique().tolist()
