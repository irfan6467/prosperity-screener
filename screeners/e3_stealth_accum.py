from screeners.base_engine import BaseEngine


class E3StealthAccum(BaseEngine):
    ENGINE_ID = "E3"
    REGIME = "NEUTRAL"
    EOD_ONLY = True

    def screen(self, df):
        return df[(df.volume > df.sma_vol_20 * 1.8) & (df.close <= df.open * 1.025) & (df.high.rolling(10).max() <= df.low.rolling(10).min() * 1.08) & (df.low.rolling(10).min() > df.ema_50) & (df.ema_50 > df.ema_200) & (df.rsi_14.between(45, 65))]
