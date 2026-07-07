"""
config.py
=========
Loads and validates application configuration from environment variables
(via a .env file). This module contains no business logic — it is only
responsible for surfacing configuration values to the rest of the app.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from bot.exceptions import ConfigurationError

# Load variables from a .env file in the project root (if present).
# This never overrides variables already set in the real environment.
load_dotenv()

DEFAULT_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


@dataclass(frozen=True)
class Settings:
    """Immutable container for runtime configuration."""

    api_key: str
    api_secret: str
    base_url: str
    log_dir: str = "logs"
    log_file: str = "app.log"


def load_settings() -> Settings:
    """
    Read configuration from environment variables and return a Settings object.

    Raises:
        ConfigurationError: if required credentials are missing.
    """
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    base_url = os.getenv("BINANCE_BASE_URL", DEFAULT_TESTNET_BASE_URL).strip()

    if not api_key or not api_secret:
        raise ConfigurationError(
            "Missing BINANCE_API_KEY or BINANCE_API_SECRET. "
            "Copy .env.example to .env and fill in your Binance Futures "
            "Testnet credentials."
        )

    return Settings(api_key=api_key, api_secret=api_secret, base_url=base_url)
