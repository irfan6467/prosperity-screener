from __future__ import annotations

import pandas as pd

from screeners.e1_macro_floor import E1MacroFloor
from screeners.e2_kinetic_squeeze import E2KineticSqueeze
from screeners.e3_stealth_accum import E3StealthAccum
from screeners.e4_btst import E4BTST
from screeners.e5_vcp import E5VCP
from screeners.e6_gap_up import E6GapUp
from screeners.e7_volume_climax import E7VolumeClimax
from screeners.e8_tightening import E8TighteningRange
from screeners.e9_ema21_bounce import E9EMA21Bounce
from screeners.e10_breakout_retest import E10BreakoutRetest
from screeners.e11_macd_cross import E11MACDCross
from screeners.e12_rsi_surge import E12RSISurge

ENGINES = {
    engine.ENGINE_ID: engine
    for engine in [
        E1MacroFloor(),
        E2KineticSqueeze(),
        E3StealthAccum(),
        E4BTST(),
        E5VCP(),
        E6GapUp(),
        E7VolumeClimax(),
        E8TighteningRange(),
        E9EMA21Bounce(),
        E10BreakoutRetest(),
        E11MACDCross(),
        E12RSISurge(),
    ]
}


def get_engines_for_regime(regime: str, is_eod: bool = False):
    return [e for e in ENGINES.values() if e.REGIME == regime and (is_eod or not e.EOD_ONLY)]


def run_all(symbols, regime, is_eod=False) -> pd.DataFrame:
    frames = [engine.run(symbols) for engine in get_engines_for_regime(regime, is_eod)]
    frames = [df for df in frames if not df.empty]
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, ignore_index=True)
    out["CONVICTION"] = out.groupby("SYMBOL")["SYMBOL"].transform("count")
    out["conviction"] = out["CONVICTION"]
    return out
