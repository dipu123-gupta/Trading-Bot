"""
utils.py
========
Small, reusable helpers for formatting console output. Kept separate from
CLI parsing/orchestration so the formatting logic is independently testable.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

try:
    from colorama import Fore, Style, init as colorama_init

    colorama_init(autoreset=True)
    _COLOR_AVAILABLE = True
except ImportError:  # colorama is optional; fall back to plain text
    _COLOR_AVAILABLE = False


def _color(text: str, color: str) -> str:
    if not _COLOR_AVAILABLE:
        return text
    colors = {
        "green": Fore.GREEN,
        "red": Fore.RED,
        "yellow": Fore.YELLOW,
        "cyan": Fore.CYAN,
    }
    return f"{colors.get(color, '')}{text}{Style.RESET_ALL}"


def print_order_summary(
    symbol: str, side: str, order_type: str, quantity: float, price: float | None
) -> None:
    """Print the pre-submission order summary block."""
    price_display = f"{price}" if price is not None else "N/A (MARKET order)"
    print("=" * 35)
    print(_color("ORDER SUMMARY", "cyan"))
    print("=" * 35)
    print(f"Symbol:   {symbol}")
    print(f"Side:     {side}")
    print(f"Type:     {order_type}")
    print(f"Quantity: {quantity}")
    print(f"Price:    {price_display}")
    print("=" * 35)


def print_order_response(response: dict[str, Any]) -> None:
    """Print the post-submission order response block."""
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", "N/A")
    symbol = response.get("symbol", "N/A")
    raw_time = response.get("updateTime") or response.get("transactTime")
    time_display = _format_timestamp(raw_time)

    print("=" * 35)
    print(_color("ORDER RESPONSE", "cyan"))
    print("=" * 35)
    print(f"Order ID:          {order_id}")
    print(f"Status:            {status}")
    print(f"Executed Quantity: {executed_qty}")
    print(f"Average Price:     {avg_price}")
    print(f"Symbol:            {symbol}")
    print(f"Time:              {time_display}")
    print("=" * 35)


def print_success() -> None:
    print(_color("✅ Order placed successfully", "green"))


def print_failure(reason: str) -> None:
    print(_color(f"❌ Order failed: {reason}", "red"))


def print_validation_error(reason: str) -> None:
    print(_color(f"⚠️  Invalid input: {reason}", "yellow"))


def _format_timestamp(raw_ms: int | None) -> str:
    if not raw_ms:
        return "N/A"
    try:
        return datetime.fromtimestamp(int(raw_ms) / 1000).strftime("%Y-%m-%d %H:%M:%S")
    except (ValueError, OSError, OverflowError):
        return str(raw_ms)
