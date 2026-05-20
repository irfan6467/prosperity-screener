from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

BLACKLIST = ["MIRCELECTR"]


class BaseEngine(ABC):
    ENGINE_ID = "BASE"
    REGIME = "NEUTRAL"
    HILTON = False
    EOD_ONLY = False
    PRIORITY = 99
    price_floor = 20
    market_cap_floor = 200

    def universal_gates(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return df
        required = {"close", "open", "volume", "ema_200"}
        if missing := required.difference(df.columns):
            return df.iloc[0:0].copy()
        out = df.copy()
        if "symbol" in out:
            out = out[~out["symbol"].astype(str).str.upper().isin(BLACKLIST)]
        if "market_cap" not in out:
            out["market_cap"] = 500
        mask = (
            out["market_cap"].between(self.market_cap_floor, 8000)
            & out["close"].between(self.price_floor, 1500)
            & (out["close"] > out["open"])
            & (out["volume"] * out["close"] > 15_000_000)
            & (out["ema_200"] > 0)
            & (out["close"] / out["ema_200"] < 2.5)
        )
        return out[mask].copy()

    @abstractmethod
    def screen(self, df: pd.DataFrame) -> pd.DataFrame:
        raise NotImplementedError

    def run(self, symbols: list[str]) -> pd.DataFrame:
        rows = []
        fetcher = self._build_fetcher()
        for symbol in symbols:
            df = fetcher.fetch_history(symbol)
            if df.empty:
                continue
            df = df.copy()
            df["symbol"] = symbol
            gated = self.universal_gates(df)
            screened = self.screen(gated)
            if screened.empty:
                continue
            screened = screened.copy()
            screened["SYMBOL"] = symbol
            screened["symbol"] = symbol
            screened["ENGINE_ID"] = self.ENGINE_ID
            screened["engine"] = self.ENGINE_ID
            screened["HILTON"] = self.HILTON
            screened["VOL_RATIO"] = screened["volume"] / screened["sma_vol_20"].replace(0, pd.NA)
            screened["vol_ratio"] = screened["VOL_RATIO"]
            rows.append(screened)
        return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()

    def _build_fetcher(self):
        try:
            from data.ohlcv_fetcher import OHLCVFetcher
        except ImportError as exc:
            raise RuntimeError("data-agent OHLCVFetcher interface is not available yet") from exc
        return OHLCVFetcher()


def between(series: pd.Series, low: float, high: float) -> pd.Series:
    return series.between(low, high)
