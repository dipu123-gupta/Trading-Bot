"""
validators.py
=============
Pure validation functions for CLI/user input.

No Binance API logic lives here — only rules that check the *shape* and
*sanity* of the data before it is ever sent over the network.
"""

from __future__ import annotations

from bot.exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def validate_symbol(symbol: str) -> str:
    """Ensure the trading symbol is a non-empty, upper-cased string."""
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol must not be empty.")
    return symbol.strip().upper()


def validate_side(side: str) -> str:
    """Ensure side is BUY or SELL."""
    normalized = (side or "").strip().upper()
    if normalized not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return normalized


def validate_order_type(order_type: str) -> str:
    """Ensure order type is MARKET or LIMIT."""
    normalized = (order_type or "").strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return normalized


def validate_quantity(quantity: float) -> float:
    """Ensure quantity is a positive number."""
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")

    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than 0, got {qty}.")
    return qty


def validate_price(price: float | None, order_type: str) -> float | None:
    """
    Ensure price is supplied and positive for LIMIT orders,
    and ignored (None) for MARKET orders.
    """
    if order_type == "MARKET":
        # MARKET orders must ignore price entirely.
        return None

    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("LIMIT orders require a --price value.")
        try:
            price_val = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price must be a number, got '{price}'.")

        if price_val <= 0:
            raise ValidationError(f"Price must be greater than 0, got {price_val}.")
        return price_val

    # Should be unreachable if validate_order_type ran first.
    raise ValidationError(f"Cannot validate price for unknown order type '{order_type}'.")


def validate_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> dict:
    """
    Run all validations for a single order request and return a clean,
    normalized dictionary ready to be used by the orders module.

    Raises:
        ValidationError: on the first rule violation encountered.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_quantity = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_quantity,
        "price": clean_price,
    }
