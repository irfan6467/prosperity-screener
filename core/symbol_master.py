from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SYMBOL_PATH = ROOT / "data" / "NSE_symbols.csv"
SOURCE_URL = "https://api.shoonya.com/NSE_symbols.txt.gz"


def download_symbol_master(exchange: str = "NSE") -> pd.DataFrame:
    SYMBOL_PATH.parent.mkdir(parents=True, exist_ok=True)
    if SYMBOL_PATH.exists():
        return pd.read_csv(SYMBOL_PATH)
    df = pd.read_csv(SOURCE_URL, compression="gzip")
    df.to_csv(SYMBOL_PATH, index=False)
    return df


def _symbols() -> pd.DataFrame:
    return download_symbol_master("NSE")


def resolve_token(symbol: str) -> str:
    df = _symbols()
    mask = df.astype(str).apply(lambda col: col.str.upper()).eq(symbol.upper()).any(axis=1)
    row = df[mask].head(1)
    if row.empty:
        raise KeyError(symbol)
    for col in ("Token", "token", "TOKEN"):
        if col in row:
            return str(row.iloc[0][col])
    return str(row.iloc[0, 0])


def resolve_symbol(token: str) -> str:
    df = _symbols()
    token_cols = [c for c in df.columns if c.lower() == "token"]
    mask = df[token_cols[0]].astype(str).eq(str(token)) if token_cols else df.iloc[:, 0].astype(str).eq(str(token))
    row = df[mask].head(1)
    if row.empty:
        raise KeyError(token)
    for col in ("TradingSymbol", "Symbol", "symbol", "SYMBOL"):
        if col in row:
            return str(row.iloc[0][col])
    return str(row.iloc[0, 1])
