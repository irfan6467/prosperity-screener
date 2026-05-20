from screeners.base_engine import BaseEngine


class E1MacroFloor(BaseEngine):
    ENGINE_ID = "E1"
    REGIME = "NEUTRAL"
    HILTON = False
    EOD_ONLY = False

    def screen(self, df):
        return df[(df.low <= df.ema_200) & (df.close > df.ema_200) & (df.close > df.open * 1.04) & (df.volume > df.sma_vol_20 * 2.0) & (df.rsi_14.between(40, 80))]
