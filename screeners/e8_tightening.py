from screeners.base_engine import BaseEngine


class E8TighteningRange(BaseEngine):
    ENGINE_ID = "E8"
    REGIME = "NEUTRAL"
    EOD_ONLY = True

    def screen(self, df):
        return df[(df.volume > df.sma_vol_20 * 1.3) & (df.high.rolling(5).max() <= df.low.rolling(5).min() * 1.06) & (df.high.rolling(10).max() > df.low.rolling(10).min() * 1.08) & (df.close > df.ema_50) & (df.ema_50 > df.ema_200) & (df.rsi_14.between(45, 72)) & (df.close > df.open * 1.02)]
