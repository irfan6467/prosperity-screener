from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / "CODEX.env"


def load_env() -> None:
    load_dotenv(ENV_PATH, override=False)
    if TRADE_MODE == "live" and (not SHOONYA_USER or not SHOONYA_TOKEN):
        raise ValueError("SHOONYA_USER and SHOONYA_TOKEN are required in live mode")


load_dotenv(ENV_PATH, override=False)

VAULT_NAV: float = float(os.getenv("VAULT_NAV", "3500"))
DAILY_KILL_LIMIT: float = float(os.getenv("DAILY_KILL_LIMIT", "175"))
BTST_CAP: float = float(os.getenv("BTST_CAP", "600"))
BTST_VAULT_THRESHOLD: float = float(os.getenv("BTST_VAULT_THRESHOLD", "8000"))
MAX_OPS: int = int(os.getenv("MAX_OPS", "2"))
TRADE_MODE: str = os.getenv("TRADE_MODE", "paper").lower()
STATIC_IP: str = os.getenv("STATIC_IP", "")
REDIS_URL: str = os.getenv("REDIS_URL", "")
SHOONYA_USER: str = os.getenv("SHOONYA_USER", "")
SHOONYA_TOKEN: str = os.getenv("SHOONYA_TOKEN", "")
PERPLEXITY_API_KEY: str = os.getenv("PERPLEXITY_API_KEY", "")
FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")

load_env()
