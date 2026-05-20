from __future__ import annotations

import pandas as pd

from data.tick_buffer import TickBuffer


class CandleBuilder:
    def __init__(self, tick_buffer: TickBuffer | None = None):
        self.tick_buffer = tick_buffer or TickBuffer()

    def build_candles(self, symbol: str, interval_min: int = 1) -> pd.DataFrame:
        ticks = self.tick_buffer.read_since(symbol, 5000)
        if not ticks:
            return pd.DataFrame(columns=["open", "high", "low", "close", "volume", "timestamp"])
        df = pd.DataFrame(ticks)
        df["timestamp"] = pd.to_datetime(df.get("timestamp", df.get("ts")), errors="coerce")
        df["price"] = pd.to_numeric(df.get("price", df.get("ltp")), errors="coerce")
        df["volume"] = pd.to_numeric(df.get("volume", df.get("vol", 0)), errors="coerce").fillna(0)
        df = df.dropna(subset=["timestamp", "price"]).sort_values("timestamp")
        rule = f"{interval_min}min"
        candles = df.set_index("timestamp").resample(rule).agg(
            open=("price", "first"),
            high=("price", "max"),
            low=("price", "min"),
            close=("price", "last"),
            volume=("volume", "sum"),
        ).dropna().reset_index()
        return candles[["open", "high", "low", "close", "volume", "timestamp"]].sort_values("timestamp")

    def get_latest_candle(self, symbol: str, interval: int = 1) -> dict:
        df = self.build_candles(symbol, interval)
        return {} if df.empty else df.iloc[-1].to_dict()
