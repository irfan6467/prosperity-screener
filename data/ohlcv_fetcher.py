from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

from core.shoonya_client import ShoonyaClient

try:
    import pandas_ta as ta
except Exception:
    ta = None

ROOT = Path(__file__).resolve().parents[1]


class OHLCVFetcher:
    def __init__(self, client: ShoonyaClient | None = None):
        self.client = client or ShoonyaClient()

    def fetch_history(self, symbol: str, interval: str = "1", days: int = 60) -> pd.DataFrame:
        cache = ROOT / "data" / "cache" / f"{symbol}_{interval}.parquet"
        cache.parent.mkdir(parents=True, exist_ok=True)
        if cache.exists():
            return pd.read_parquet(cache)
        api = self.client.api
        start = int(time.time() - days * 86400)
        raw = api.get_time_price_series(exchange="NSE", token=symbol, starttime=start, interval=interval) if api else []
        df = pd.DataFrame(raw or [])
        if df.empty:
            df = pd.DataFrame(columns=["open", "high", "low", "close", "volume", "timestamp"])
        df = self._normalize(df)
        df = self._indicators(df)
        df.to_parquet(cache, index=False)
        return df

    def _normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        rename = {"into": "open", "inth": "high", "intl": "low", "intc": "close", "intv": "volume", "time": "timestamp"}
        df = df.rename(columns=rename)
        for col in ("open", "high", "low", "close", "volume"):
            df[col] = pd.to_numeric(df.get(col, 0), errors="coerce").fillna(0)
        df["timestamp"] = pd.to_datetime(df.get("timestamp", pd.Timestamp.utcnow()), errors="coerce")
        return df.sort_values("timestamp").reset_index(drop=True)

    def _indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]
        df["ema_21"] = close.ewm(span=21, adjust=False).mean()
        df["ema_50"] = close.ewm(span=50, adjust=False).mean()
        df["ema_55"] = close.ewm(span=55, adjust=False).mean()
        df["ema_200"] = close.ewm(span=200, adjust=False).mean()
        typical = (high + low + close) / 3
        df["vwap"] = (typical * volume).cumsum() / volume.replace(0, pd.NA).cumsum()
        delta = close.diff()
        gain = delta.clip(lower=0).rolling(14).mean()
        loss = (-delta.clip(upper=0)).rolling(14).mean()
        rs = gain / loss.replace(0, pd.NA)
        df["rsi_14"] = (100 - (100 / (1 + rs))).fillna(50)
        ema12 = close.ewm(span=12, adjust=False).mean()
        ema26 = close.ewm(span=26, adjust=False).mean()
        df["macd"] = ema12 - ema26
        df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
        df["sma_vol_20"] = volume.rolling(20).mean().fillna(volume)
        df["sma_20"] = close.rolling(20).mean().fillna(close)
        return df
