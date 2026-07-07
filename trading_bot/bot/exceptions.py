"""
exceptions.py
=============
Custom exception hierarchy for the trading bot.

Keeping exceptions centralized makes it easy to catch specific failure
modes at the CLI layer and print clean, human-readable messages instead
of raw stack traces.
"""


class TradingBotError(Exception):
    """Base class for all trading bot exceptions."""


class ValidationError(TradingBotError):
    """Raised when user-supplied input fails validation rules."""


class ConfigurationError(TradingBotError):
    """Raised when required configuration (e.g. API keys) is missing or invalid."""


class BinanceAPIError(TradingBotError):
    """Raised when the Binance API returns an error response."""

    def __init__(self, message: str, code: int | None = None) -> None:
        self.code = code
        super().__init__(message)


class NetworkError(TradingBotError):
    """Raised on connection timeouts, DNS failures, or other network issues."""


class OrderExecutionError(TradingBotError):
    """Raised when an order could not be placed for a business reason
    (e.g. insufficient balance, invalid symbol, invalid quantity)."""
