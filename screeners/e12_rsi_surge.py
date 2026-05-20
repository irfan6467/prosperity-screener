from screeners.base_engine import BaseEngine


class E12RSISurge(BaseEngine):
    ENGINE_ID = "E12"
    REGIME = "MOMENTUM"

    def screen(self, df):
        return df[(df.rsi_14 > 55) & (df.rsi_14.shift(1) < 45) & (df.close > df.ema_50) & (df.close > df.ema_200) & (df.macd > df.macd_signal) & (df.volume > df.sma_vol_20 * 2.0) & (df.close > df.open * 1.03)]
