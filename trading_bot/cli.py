#!/usr/bin/env python3
"""
cli.py
======
Command-line entry point for the Binance Futures Testnet trading bot.

Usage:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 110000

Bonus feature implemented: confirmation prompt before placing an order
(skippable with --yes for scripted/non-interactive use).
"""

from __future__ import annotations

import argparse
import sys

from bot.client import BinanceFuturesClient
from bot.config import load_settings
from bot.exceptions import (
    BinanceAPIError,
    ConfigurationError,
    NetworkError,
    OrderExecutionError,
    ValidationError,
)
from bot.logging_config import get_logger
from bot.orders import place_order
from bot.utils import (
    print_failure,
    print_order_response,
    print_order_summary,
    print_success,
    print_validation_error,
)
from bot.validators import validate_order_request

logger = get_logger()


def build_arg_parser() -> argparse.ArgumentParser:
    """Construct the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="Place MARKET or LIMIT orders on Binance Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument(
        "--price", required=False, type=float, default=None,
        help="Limit price (required for LIMIT orders, ignored for MARKET orders)",
    )
    parser.add_argument(
        "--yes", action="store_true",
        help="Skip the confirmation prompt and place the order immediately.",
    )
    return parser


def confirm_order(yes_flag: bool) -> bool:
    """Ask the user to confirm before sending the order, unless --yes was passed."""
    if yes_flag:
        return True
    try:
        answer = input("Proceed with this order? [y/N]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    return answer in ("y", "yes")


def run(argv: list[str] | None = None) -> int:
    """
    Main CLI workflow. Returns a process exit code:
        0 - success
        1 - validation error / user cancelled
        2 - configuration error
        3 - order execution / network / API error
    """
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    # --- Step 1: Validate input ---
    try:
        clean = validate_order_request(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.warning("Validation failed: %s", exc)
        print_validation_error(str(exc))
        return 1

    print_order_summary(
        clean["symbol"], clean["side"], clean["type"], clean["quantity"], clean["price"]
    )

    if not confirm_order(args.yes):
        print("Order cancelled by user.")
        return 1

    # --- Step 2: Load configuration ---
    try:
        settings = load_settings()
    except ConfigurationError as exc:
        logger.error("Configuration error: %s", exc)
        print_failure(str(exc))
        return 2

    # --- Step 3: Place the order ---
    try:
        client = BinanceFuturesClient(settings)
        response = place_order(
            client,
            symbol=clean["symbol"],
            side=clean["side"],
            order_type=clean["type"],
            quantity=clean["quantity"],
            price=clean["price"],
        )
    except (OrderExecutionError, BinanceAPIError, NetworkError) as exc:
        logger.error("Order failed: %s", exc)
        print_failure(str(exc))
        return 3
    except Exception as exc:  # noqa: BLE001 - last-resort safety net, never crash
        logger.exception("Unexpected error while placing order")
        print_failure(f"Unexpected error: {exc}")
        return 3

    print_order_response(response)
    print_success()
    return 0


if __name__ == "__main__":
    sys.exit(run())
