from __future__ import annotations

import logging
from datetime import date
from pathlib import Path

from data.eod_downloader import load_universe
from ghost.ghost_logger import GhostLogger
from regime.nifty_checker import RegimeChecker
from risk.kill_switch import KillSwitch
from screeners import registry

log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[1]


def run_eod():
    regime = RegimeChecker().get_regime()
    universe = load_universe()
    signals = registry.run_all(universe, regime, is_eod=True)
    ghost = GhostLogger()
    for _, row in signals.iterrows():
        ghost.update_eod(row.get("SYMBOL", row.get("symbol")), row.get("close", row.get("price", 0)))
    alpha = ghost.compute_alpha()
    target = ROOT / "ghost" / f"alpha_{date.today().isoformat()}.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    alpha.to_csv(target, index=False)
    KillSwitch().reset()
    log.info("EOD COMPLETE | Regime:%s | Signals:%s | Alpha:%s", regime, len(signals), len(alpha))
