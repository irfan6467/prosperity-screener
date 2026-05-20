import pandas as pd

from screeners.base_engine import BaseEngine
from screeners.e2_kinetic_squeeze import E2KineticSqueeze
from screeners.e4_btst import E4BTST
from screeners.e6_gap_up import E6GapUp
from screeners.e7_volume_climax import E7VolumeClimax
from screeners.registry import get_engines_for_regime


class Dummy(BaseEngine):
    def screen(self, df):
        return df


def frame(**overrides):
    rows = []
    for i in range(12):
        row = dict(symbol="ABC", market_cap=500, open=95, high=101, low=94, close=100, volume=300000, ema_21=80, ema_50=80, ema_55=78, ema_200=75, sma_20=80, sma_vol_20=100000, rsi_14=65, macd=2, macd_signal=1)
        row.update(overrides)
        rows.append(row)
    return pd.DataFrame(rows)


def test_universal_gates_rejects_etf_penny_red():
    engine = Dummy()
    assert engine.universal_gates(frame(ema_200=0)).empty
    assert engine.universal_gates(frame(close=15)).empty
    assert engine.universal_gates(frame(open=100, close=90)).empty


def test_hilton_engines_reject_upper_wick():
    df = frame(close=100, high=110, volume=600000, open=90)
    for cls in (E2KineticSqueeze, E4BTST, E6GapUp, E7VolumeClimax):
        assert cls().screen(df).empty


def test_e6_synthetic_pass():
    df = frame(open=103, close=110, high=112, volume=300000, ema_50=90)
    df.loc[0, "close"] = 100
    assert not E6GapUp().screen(df).empty


def test_e1_excluded_in_momentum_regime():
    ids = [engine.ENGINE_ID for engine in get_engines_for_regime("MOMENTUM")]
    assert "E1" not in ids
