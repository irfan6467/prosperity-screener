from screeners.base_engine import BaseEngine


class E5VCP(BaseEngine):
    ENGINE_ID = "E5"
    REGIME = "NEUTRAL"
    EOD_ONLY = True
    price_floor = 50
    market_cap_floor = 500

    def screen(self, df):
        return df[(df.close >= df.high.rolling(252).max() * 0.93) & (df.high.rolling(5).max() <= df.low.rolling(5).min() * 1.05) & (df.volume <= df.sma_vol_20 * 0.75) & (df.ema_21 > df.ema_55) & (df.ema_55 > df.ema_200) & (df.rsi_14.between(50, 75)) & (df.close > df.open * 1.03)]
