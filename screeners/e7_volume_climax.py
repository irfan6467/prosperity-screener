from screeners.base_engine import BaseEngine


class E7VolumeClimax(BaseEngine):
    ENGINE_ID = "E7"
    REGIME = "MOMENTUM"
    HILTON = True

    def screen(self, df):
        return df[(df.volume > df.sma_vol_20 * 5.0) & (df.close > df.open * 1.05) & (df.close > df.ema_21) & (df.rsi_14 > 55) & (df.close >= df.high * 0.96)]
