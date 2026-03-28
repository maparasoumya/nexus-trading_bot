import argparse
import logging
import sys

from bot.client import get_keys
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import validate_inputs

setup_logging()
logger = logging.getLogger(__name__)


def print_request_summary(symbol, side, order_type, quantity, price):
    print("\nOrder Request Summary")
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Order Type : {order_type}")
    print(f"  Quantity   : {quantity}")
    if order_type == "LIMIT":
        print(f"  Price      : {price}")
    print()


def print_order_response(data):
    print("Order Response")
    print(f"  Order ID      : {data.get('orderId', 'N/A')}")
    print(f"  Status        : {data.get('status', 'N/A')}")
    print(f"  Symbol        : {data.get('symbol', 'N/A')}")
    print(f"  Side          : {data.get('side', 'N/A')}")
    print(f"  Type          : {data.get('type', 'N/A')}")
    print(f"  Orig Qty      : {data.get('origQty', 'N/A')}")
    print(f"  Executed Qty  : {data.get('executedQty', 'N/A')}")
    avg = data.get("avgPrice") or "0"
    print(f"  Avg Price     : {float(avg):,.2f} USDT" if avg else "  Avg Price     : N/A")
    print(f"  Time in Force : {data.get('timeInForce', 'N/A')}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Place orders on Binance Futures Testnet (USDT-M)"
    )
    parser.add_argument("--symbol",   required=True,             help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side",     required=True,             help="BUY or SELL")
    parser.add_argument("--type",     required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=float,  help="Order quantity")
    parser.add_argument("--price",                  type=float,  help="Limit price (required for LIMIT orders)")
    args = parser.parse_args()

    symbol     = args.symbol.upper()
    side       = args.side.upper()
    order_type = args.order_type.upper()

    try:
        validate_inputs(symbol, side, order_type, args.quantity, args.price)
    except ValueError as exc:
        logger.error("Validation failed: %s", exc)
        print(f"Validation error: {exc}")
        sys.exit(1)

    try:
        api_key, api_secret = get_keys()
    except ValueError as exc:
        logger.error("Credential error: %s", exc)
        print(f"Credential error: {exc}")
        sys.exit(1)

    logger.info(
        "Order request | symbol=%s | side=%s | type=%s | quantity=%s | price=%s",
        symbol, side, order_type, args.quantity, args.price,
    )

    print_request_summary(symbol, side, order_type, args.quantity, args.price)

    try:
        response = place_order(
            api_key, api_secret,
            symbol, side, order_type,
            args.quantity, args.price,
        )
    except (ConnectionError, TimeoutError, RuntimeError) as exc:
        logger.error("Order failed: %s", exc)
        print(f"Order failed: {exc}")
        sys.exit(1)

    print_order_response(response)
    print("Order placed successfully.")


if __name__ == "__main__":
    main()
