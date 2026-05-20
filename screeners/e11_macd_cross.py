from screeners.base_engine import BaseEngine


class E11MACDCross(BaseEngine):
    ENGINE_ID = "E11"
    REGIME = "NEUTRAL"

    def screen(self, df):
        crossed = (df.macd > df.macd_signal) & (df.macd.shift(1) <= df.macd_signal.shift(1))
        return df[crossed & (df.macd > 0) & (df.close > df.ema_50) & (df.rsi_14.between(50, 78)) & (df.close > df.open * 1.02) & (df.volume > df.sma_vol_20 * 1.5)]
