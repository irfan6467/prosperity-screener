from screeners.base_engine import BaseEngine


class E10BreakoutRetest(BaseEngine):
    ENGINE_ID = "E10"
    REGIME = "NEUTRAL"

    def screen(self, df):
        high20 = df.high.rolling(20).max()
        return df[(df.volume > df.sma_vol_20 * 1.8) & (df.close > df.ema_50) & (df.close > df.ema_200) & (df.rsi_14.between(50, 75)) & (df.close >= high20 * 0.95) & (df.low <= high20 * 0.97) & (df.close > df.open * 1.03)]
