from __future__ import annotations

import math
import threading
import time
from typing import Callable

try:
    from NorenRestApiPy.NorenApi import NorenApi
except Exception:
    NorenApi = None


class ShoonyaClient:
    _instance: "ShoonyaClient | None" = None
    _instance_lock = threading.Lock()

    def __new__(cls) -> "ShoonyaClient":
        with cls._instance_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init()
        return cls._instance

    def _init(self) -> None:
        self.lock = threading.Lock()
        self.logged_in = False
        self.api = NorenApi(
            host="https://api.shoonya.com/NorenWClientTP/",
            websocket="wss://api.shoonya.com/NorenWSTP/",
        ) if NorenApi else None

    def login(self, user: str, token: str) -> bool:
        if not self.api:
            self.logged_in = False
            return False
        result = self.api.login(userid=user, password=token, twoFA=token)
        ok = bool(result and result.get("stat") == "Ok")
        if not ok:
            raise ConnectionError("Shoonya login failed")
        self.logged_in = True
        return True

    def logout(self) -> None:
        if self.api and self.logged_in:
            self.api.logout()
        self.logged_in = False

    def subscribe_ticks(self, token_list: list[str], on_tick: Callable) -> None:
        if self.api:
            self.api.start_websocket(subscribe_callback=on_tick)
            self.api.subscribe(token_list)

    def unsubscribe(self, token_list: list[str]) -> None:
        if self.api:
            self.api.unsubscribe(token_list)

    def _reconnect(self) -> None:
        with self.lock:
            delay = 2
            while True:
                try:
                    if self.api:
                        self.api.close_websocket()
                    return
                except Exception:
                    time.sleep(delay)
                    delay = min(delay * 2, 60)

    def _ltp(self, symbol: str, exchange: str) -> float:
        if not self.api:
            return math.nan
        quote = self.api.get_quotes(exchange=exchange, token=symbol) or {}
        return float(quote.get("lp") or quote.get("ltp") or 0)

    def place_limit_order(
        self,
        symbol: str,
        qty: int,
        price: float,
        side: str = "B",
        exchange: str = "NSE",
        product: str = "I",
    ) -> dict:
        ltp = self._ltp(symbol, exchange)
        if ltp and not math.isnan(ltp) and abs(price - ltp) / ltp > 0.002:
            raise ValueError("limit price outside 0.2% of LTP")
        if not self.api:
            raise ConnectionError("Shoonya API unavailable")
        return self.api.place_order(
            buy_or_sell=side,
            product_type=product,
            exchange=exchange,
            tradingsymbol=symbol,
            quantity=qty,
            discloseqty=0,
            price_type="LMT",
            price=price,
            trigger_price=None,
            retention="DAY",
            remarks="antigravity",
        )

    def cancel_order(self, order_id: str) -> dict:
        return self.api.cancel_order(orderno=order_id) if self.api else {}

    def get_order_status(self, order_id: str) -> dict:
        if not self.api:
            return {}
        for order in self.api.get_order_book() or []:
            if str(order.get("norenordno")) == str(order_id):
                return order
        return {}
