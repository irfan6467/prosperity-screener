from screeners.base_engine import BaseEngine


class E2KineticSqueeze(BaseEngine):
    ENGINE_ID = "E2"
    REGIME = "MOMENTUM"
    HILTON = True
    EOD_ONLY = False

    def screen(self, df):
        return df[(df.close > df.sma_20) & (df.close > df.ema_50) & (df.volume > df.sma_vol_20 * 3.0) & (df.close >= df.high.rolling(10).max() * 0.995) & (df.rsi_14 > 60) & (df.close > df.open * 1.03) & (df.close >= df.high * 0.96)]
