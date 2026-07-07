"""
client.py
=========
Responsible ONLY for:
  - Initializing the Binance Futures Testnet client
  - Authentication
  - Sending requests / receiving raw responses

Contains no business/validation logic — that lives in orders.py and
validators.py. Every low-level failure (auth, network, API error) is
translated into one of our own exception types so callers never need
to know about python-binance's internals.
"""

from __future__ import annotations

import time
from typing import Any

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import Timeout as RequestsTimeout

from bot.config import Settings
from bot.exceptions import BinanceAPIError, NetworkError
from bot.logging_config import get_logger

logger = get_logger()


class BinanceFuturesClient:
    """Thin wrapper around python-binance's Client, scoped to Futures Testnet."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = Client(
            api_key=settings.api_key,
            api_secret=settings.api_secret,
            testnet=True,
        )
        # Ensure the underlying client talks to the Futures Testnet host.
        self._client.FUTURES_URL = settings.base_url + "/fapi"

    def send_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Send a new order to Binance Futures Testnet.

        Args:
            payload: kwargs accepted by python-binance's futures_create_order,
                      e.g. {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET",
                            "quantity": 0.001}

        Returns:
            The raw JSON response from Binance as a dict.

        Raises:
            BinanceAPIError: if Binance rejects the request (bad symbol,
                insufficient balance, invalid quantity, etc.)
            NetworkError: on timeouts, DNS failures, or connection errors.
        """
        endpoint = "/fapi/v1/order"
        start = time.perf_counter()

        logger.info("Request -> endpoint=%s payload=%s", endpoint, payload)

        try:
            response = self._client.futures_create_order(**payload)
        except BinanceAPIException as exc:
            elapsed = time.perf_counter() - start
            logger.error(
                "Binance API error -> endpoint=%s code=%s message=%s elapsed=%.3fs",
                endpoint, exc.code, exc.message, elapsed,
            )
            raise BinanceAPIError(exc.message, code=exc.code) from exc
        except BinanceRequestException as exc:
            elapsed = time.perf_counter() - start
            logger.error(
                "Malformed request/response -> endpoint=%s error=%s elapsed=%.3fs",
                endpoint, exc, elapsed,
            )
            raise BinanceAPIError(str(exc)) from exc
        except (RequestsConnectionError, RequestsTimeout) as exc:
            elapsed = time.perf_counter() - start
            logger.error(
                "Network error -> endpoint=%s error=%s elapsed=%.3fs",
                endpoint, exc, elapsed,
            )
            raise NetworkError(
                "Could not reach Binance Testnet. Check your internet connection."
            ) from exc
        except Exception as exc:  # noqa: BLE001 - last-resort safety net
            elapsed = time.perf_counter() - start
            logger.exception(
                "Unexpected exception -> endpoint=%s elapsed=%.3fs", endpoint, elapsed
            )
            raise BinanceAPIError(f"Unexpected error contacting Binance: {exc}") from exc

        elapsed = time.perf_counter() - start
        logger.info(
            "Response <- endpoint=%s status=OK elapsed=%.3fs response=%s",
            endpoint, elapsed, response,
        )
        return response
