from __future__ import annotations

import json
import logging

from api.ws_manager import signals_manager
from data.eod_downloader import load_universe
from data.tick_buffer import TickBuffer
from ghost.ghost_logger import GhostLogger
from regime.nifty_checker import RegimeChecker
from risk.signal_ranker import SignalRanker
from risk.time_gate import TimeGate
from screeners import registry

log = logging.getLogger(__name__)


async def run_intraday_scan():
    if not TimeGate.can_enter():
        return
    regime = RegimeChecker().get_regime()
    if regime == "DEFENSIVE":
        return
    universe = load_universe()
    signals = registry.run_all(universe, regime, is_eod=False)
    ranked = SignalRanker().rank(signals, regime)
    ghost = GhostLogger()
    for _, row in ranked.iterrows():
        ghost.log_signal(row.get("SYMBOL", row.get("symbol")), row.get("ENGINE_ID", row.get("engine")), row.get("close", row.get("price")), row.get("sl"), row.get("target"), regime, traded=False)
    payload = ranked.to_json(orient="records", date_format="iso")
    client = TickBuffer().client
    if client:
        client.set("SIGNALS:LATEST", payload)
    await signals_manager.broadcast(json.loads(payload))
    log.info("intraday_scan_complete signals=%s", len(ranked))
