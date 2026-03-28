import re


VALID_SYMBOL_RE = re.compile(r"^[A-Z]{2,20}$")


def validate_inputs(symbol, side, order_type, quantity, price):
    if not symbol or not VALID_SYMBOL_RE.match(symbol.upper()):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected uppercase letters only, e.g. BTCUSDT."
        )

    if side not in ("BUY", "SELL"):
        raise ValueError(f"Invalid side '{side}'. Must be BUY or SELL.")

    if order_type not in ("MARKET", "LIMIT"):
        raise ValueError(f"Invalid order type '{order_type}'. Must be MARKET or LIMIT.")

    if quantity is None or quantity <= 0:
        raise ValueError("Quantity must be a positive number.")

    if order_type == "LIMIT":
        if price is None:
            raise ValueError("Price is required for LIMIT orders.")
        if price <= 0:
            raise ValueError("Price must be a positive number.")
