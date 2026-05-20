from __future__ import annotations

from pathlib import Path

import pandas as pd
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ghost.ghost_logger import PORTFOLIO
from orders.order_router import OrderBlocked, OrderRouter
from orders.paper_trade import LEDGER

router = APIRouter(prefix="/orders")


class OrderIn(BaseModel):
    symbol: str
    qty: int
    price: float
    side: str


@router.post("/place")
def place(order: OrderIn):
    try:
        return OrderRouter().route(order.symbol, order.qty, order.price, order.side)
    except OrderBlocked as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/history")
def history():
    path = Path(LEDGER)
    if not path.exists():
        return []
    return pd.read_csv(path).tail(50).to_dict("records")


@router.get("/ghost")
def ghost():
    path = Path(PORTFOLIO)
    if not path.exists():
        return []
    return pd.read_csv(path).to_dict("records")
