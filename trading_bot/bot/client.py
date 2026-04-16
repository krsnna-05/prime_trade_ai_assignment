import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests


class BinanceAPIError(RuntimeError):
    """Raised for non-2xx responses from Binance API."""


class NetworkError(RuntimeError):
    """Raised for network-level request failures."""


class BinanceFuturesClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str,
        recv_window: int,
        timeout: int,
        logger,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.recv_window = recv_window
        self.timeout = timeout
        self.logger = logger
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign(self, query_string: str) -> str:
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        request_params: Dict[str, Any] = params.copy() if params else {}

        if signed:
            request_params["timestamp"] = int(time.time() * 1000)
            request_params["recvWindow"] = self.recv_window
            query_string = urlencode(request_params, doseq=True)
            request_params["signature"] = self._sign(query_string)

        self.logger.info(
            "request method=%s path=%s params=%s",
            method,
            path,
            request_params,
        )

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=request_params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("network_error path=%s", path)
            raise NetworkError(str(exc)) from exc

        response_text = response.text
        self.logger.info(
            "response status_code=%s path=%s body=%s",
            response.status_code,
            path,
            response_text,
        )

        try:
            payload = response.json()
        except ValueError:
            raise BinanceAPIError(
                f"unexpected non-JSON response: {response_text[:200]}"
            ) from None

        if response.status_code >= 400:
            code = payload.get("code")
            msg = payload.get("msg", "unknown API error")
            raise BinanceAPIError(f"Binance API error {code}: {msg}")

        return payload

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = price

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
