from __future__ import annotations

import logging
from datetime import datetime

from data.eod_downloader import download_nse_eod, load_universe
from data.tick_buffer import TickBuffer
from regime.nifty_checker import RegimeChecker

log = logging.getLogger(__name__)


def run_premarket():
    try:
        universe = load_universe()
        download_nse_eod(universe)
        redis_client = TickBuffer().client
        checker = RegimeChecker()
        checker.publish_regime(redis_client)
        regime = checker.get_regime()
        log.info("PRE-MARKET COMPLETE | Regime:%s | Universe:%s | %s", regime, len(universe), datetime.utcnow().isoformat())
    except Exception:
        log.exception("premarket_failed")
