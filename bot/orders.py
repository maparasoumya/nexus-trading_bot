import time
import hmac
import hashlib
import logging
import requests
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

BASE_URL = "https://testnet.binancefuture.com"
RECV_WINDOW = 5000


def place_order(api_key, api_secret, symbol, side, order_type, quantity, price=None):
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "timestamp": int(time.time() * 1000),
        "recvWindow": RECV_WINDOW,
    }

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price required for LIMIT order")
        params["price"] = price
        params["timeInForce"] = "GTC"

    query_string = urlencode(params)

    # Fix: hmac.new() is the correct constructor (not hmac.new)
    signature = hmac.new(
        api_secret.encode("utf-8"),
        query_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    params["signature"] = signature

    headers = {"X-MBX-APIKEY": api_key}
    url = BASE_URL + "/fapi/v1/order"

    logger.info(
        "Sending order request | url=%s | params=%s",
        url,
        {k: v for k, v in params.items() if k != "signature"},
    )

    try:
        response = requests.post(url, headers=headers, data=params, timeout=10)
    except requests.exceptions.ConnectionError as exc:
        logger.error("Network connection error: %s", exc)
        raise ConnectionError(f"Could not reach Binance testnet: {exc}") from exc
    except requests.exceptions.Timeout as exc:
        logger.error("Request timed out: %s", exc)
        raise TimeoutError("Request to Binance testnet timed out") from exc
    except requests.exceptions.RequestException as exc:
        logger.error("Unexpected network error: %s", exc)
        raise RuntimeError(f"Network error: {exc}") from exc

    logger.info(
        "Raw response | status=%s | body=%s",
        response.status_code,
        response.text,
    )

    data = response.json()

    # Binance returns error details in JSON even on non-2xx; error codes are negative
    if isinstance(data, dict) and data.get("code", 0) < 0:
        msg = data.get("msg", "Unknown API error")
        logger.error("Binance API error | code=%s | msg=%s", data["code"], msg)
        raise RuntimeError(f"Binance API error {data['code']}: {msg}")

    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as exc:
        logger.error("HTTP error: %s", exc)
        raise RuntimeError(f"HTTP error from Binance: {exc}") from exc

    logger.info(
        "Order placed successfully | orderId=%s | status=%s | executedQty=%s | avgPrice=%s",
        data.get("orderId"),
        data.get("status"),
        data.get("executedQty"),
        data.get("avgPrice"),
    )

    return data