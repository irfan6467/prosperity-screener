from screeners.base_engine import BaseEngine


class E4BTST(BaseEngine):
    ENGINE_ID = "E4"
    REGIME = "MOMENTUM"
    HILTON = True
    EOD_ONLY = True

    def screen(self, df):
        return df[(df.close >= df.high * 0.998) & (df.close > df.open * 1.06) & (df.volume > df.sma_vol_20 * 2.5) & (df.high > df.open * 1.05) & (df.low > df.open * 0.97) & (df.close > df.ema_50) & (df.ema_50 > df.ema_200) & (df.rsi_14 > 60) & (df.close >= df.high * 0.96)]
