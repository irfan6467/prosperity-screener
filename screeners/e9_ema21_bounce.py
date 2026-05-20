from screeners.base_engine import BaseEngine


class E9EMA21Bounce(BaseEngine):
    ENGINE_ID = "E9"
    REGIME = "NEUTRAL"
    price_floor = 40

    def screen(self, df):
        return df[(df.volume > df.sma_vol_20 * 1.5) & (df.low <= df.ema_21) & (df.close > df.ema_21) & (df.ema_21 > df.ema_50) & (df.ema_50 > df.ema_200) & (df.rsi_14.between(50, 72)) & (df.close > df.open * 1.025)]
