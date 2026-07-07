"""
orders.py
=========
Business logic for placing orders. No CLI code lives here — this module
takes already-validated, normalized data and turns it into calls against
the BinanceFuturesClient.
"""

from __future__ import annotations

from typing import Any

from bot.client import BinanceFuturesClient
from bot.exceptions import OrderExecutionError, BinanceAPIError
from bot.logging_config import get_logger

logger = get_logger()

# Common "insufficient balance" / "invalid symbol" style error codes returned
# by Binance so we can translate them into friendlier business messages.
_KNOWN_ERROR_HINTS = {
    -2019: "Insufficient balance/margin to place this order.",
    -1121: "Invalid symbol. Double-check the trading pair (e.g. BTCUSDT).",
    -1013: "Quantity or price does not meet Binance's filter rules "
           "(min notional, step size, or tick size).",
    -2010: "Order would trigger an immediate liquidation or violate account rules.",
}


def _translate_api_error(exc: BinanceAPIError) -> str:
    """Return a friendlier message for known Binance error codes, else the raw message."""
    if exc.code in _KNOWN_ERROR_HINTS:
        return _KNOWN_ERROR_HINTS[exc.code]
    return str(exc)


def place_market_order(
    client: BinanceFuturesClient, symbol: str, side: str, quantity: float
) -> dict[str, Any]:
    """
    Place a MARKET order.

    Raises:
        OrderExecutionError: on any business-level failure (bad symbol,
            insufficient balance, etc.)
    """
    payload = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }
    try:
        return client.send_order(payload)
    except BinanceAPIError as exc:
        friendly = _translate_api_error(exc)
        logger.warning("MARKET order rejected: %s", friendly)
        raise OrderExecutionError(friendly) from exc


def place_limit_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> dict[str, Any]:
    """
    Place a LIMIT order.

    Raises:
        OrderExecutionError: on any business-level failure (bad symbol,
            insufficient balance, invalid price/quantity precision, etc.)
    """
    payload = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }
    try:
        return client.send_order(payload)
    except BinanceAPIError as exc:
        friendly = _translate_api_error(exc)
        logger.warning("LIMIT order rejected: %s", friendly)
        raise OrderExecutionError(friendly) from exc


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> dict[str, Any]:
    """
    Dispatch to the correct order function based on order_type.

    Assumes input has already been validated/normalized by validators.py.
    """
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    if order_type == "LIMIT":
        assert price is not None, "LIMIT orders must have a price by this point"
        return place_limit_order(client, symbol, side, quantity, price)

    # Should be unreachable given upstream validation.
    raise OrderExecutionError(f"Unsupported order type: {order_type}")
