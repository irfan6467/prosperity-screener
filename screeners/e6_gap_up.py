from screeners.base_engine import BaseEngine


class E6GapUp(BaseEngine):
    ENGINE_ID = "E6"
    REGIME = "MOMENTUM"
    HILTON = True
    EOD_ONLY = False
    PRIORITY = 1

    def screen(self, df):
        prev_close = df.close.shift(1)
        return df[(df.volume > df.sma_vol_20 * 2.0) & (df.close > df.open * 1.04) & (df.open > prev_close * 1.02) & (df.close > prev_close * 1.06) & (df.rsi_14 > 55) & (df.close > df.ema_50) & (df.close >= df.high * 0.96)]
