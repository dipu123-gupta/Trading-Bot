# Binance Futures Testnet Trading Bot

A clean, modular Python CLI trading bot for placing **MARKET** and **LIMIT**
orders on **Binance Futures Testnet (USDT-M)**. Built with production-quality
practices: layered architecture, full input validation, structured logging,
and graceful error handling — no stack traces are ever shown to the user.

## Features

- Places **MARKET** and **LIMIT** orders, both **BUY** and **SELL**
- Full CLI argument validation before any network call is made
- Clean separation of concerns: API client, order logic, validation, logging,
  and configuration each live in their own module
- Rotating file logging (`logs/app.log`) capturing every request, response,
  validation failure, and exception with timestamps and execution time
- Friendly, human-readable error messages for API errors, insufficient
  balance, invalid symbols, network failures, and unexpected exceptions
- Colored terminal output (via `colorama`) with a clear order summary and
  order response block
- **Bonus feature:** confirmation prompt before submitting an order
  (skippable with `--yes` for scripting/automation)
- Credentials loaded securely from a `.env` file — never hardcoded

## Folder Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py            # Binance client init, auth, request/response only
│   ├── orders.py             # place_market_order(), place_limit_order()
│   ├── validators.py         # reusable input validation functions
│   ├── logging_config.py     # rotating file + console logging setup
│   ├── config.py             # loads API_KEY / API_SECRET / BASE_URL from .env
│   └── exceptions.py         # custom exception hierarchy
├── cli.py                    # CLI entry point (argparse)
├── logs/                     # created automatically, holds app.log
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

**1. Clone / unzip the project, then create a virtual environment:**

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

**2. Install dependencies:**

```bash
pip install -r requirements.txt
```

**3. Configure your credentials:**

```bash
cp .env.example .env
```

Then open `.env` and fill in your keys:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

## How to Generate Binance Testnet API Keys

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with a GitHub account (no real Binance account required)
3. Once logged in, locate the **API Key** panel on the dashboard
4. Generate a new API Key/Secret pair
5. Copy both values into your `.env` file
6. The testnet account is pre-funded with virtual USDT for placing test orders

## How to Run

**MARKET order:**

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**LIMIT order:**

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 110000
```

**Skip the confirmation prompt** (useful for scripts/CI):

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --yes
```

## CLI Arguments

| Argument     | Required          | Description                                 |
|--------------|-------------------|----------------------------------------------|
| `--symbol`   | Yes               | Trading pair, e.g. `BTCUSDT`                 |
| `--side`     | Yes               | `BUY` or `SELL`                              |
| `--type`     | Yes               | `MARKET` or `LIMIT`                          |
| `--quantity` | Yes               | Order quantity (must be > 0)                 |
| `--price`    | Only for `LIMIT`  | Limit price (must be > 0, ignored for MARKET)|
| `--yes`      | No                | Skip the confirmation prompt                 |

## Sample Console Output

```
===================================
ORDER SUMMARY
===================================
Symbol:   BTCUSDT
Side:     BUY
Type:     MARKET
Quantity: 0.001
Price:    N/A (MARKET order)
===================================
Proceed with this order? [y/N]: y
===================================
ORDER RESPONSE
===================================
Order ID:          123456789
Status:            FILLED
Executed Quantity: 0.001
Average Price:     43250.50
Symbol:            BTCUSDT
Time:              2026-07-07 12:34:56
===================================
✅ Order placed successfully
```

On failure:

```
❌ Order failed: Insufficient balance/margin to place this order.
```

On invalid input (no network call is made):

```
⚠️  Invalid input: LIMIT orders require a --price value.
```

## Sample Log Output (`logs/app.log`)

```
2026-07-07 12:34:56 | INFO     | trading_bot | Request -> endpoint=/fapi/v1/order payload={'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001}
2026-07-07 12:34:56 | INFO     | trading_bot | Response <- endpoint=/fapi/v1/order status=OK elapsed=0.412s response={...}
2026-07-07 12:35:10 | WARNING  | trading_bot | Validation failed: Quantity must be greater than 0, got -1.0.
2026-07-07 12:36:02 | ERROR    | trading_bot | Binance API error -> endpoint=/fapi/v1/order code=-2019 message=Account has insufficient balance for requested action. elapsed=0.201s
```

Logs rotate automatically at 5 MB, keeping up to 5 backup files, so the log
directory never grows unbounded.

## Error Handling Coverage

The bot gracefully handles, without ever crashing or showing a stack trace:

- Invalid CLI input (empty symbol, bad side/type, non-positive quantity/price)
- Missing/invalid API keys (clear configuration error)
- Binance API errors (invalid symbol, insufficient balance, filter violations)
- Network issues (connection timeout, no internet, DNS failure)
- Malformed/unexpected API responses
- Any other unexpected exception (caught as a last-resort safety net)

Each of these produces a specific, non-zero exit code so the CLI can be used
reliably in scripts:

| Exit Code | Meaning                                  |
|-----------|-------------------------------------------|
| `0`       | Order placed successfully                 |
| `1`       | Validation error or user cancelled         |
| `2`       | Configuration error (missing credentials)  |
| `3`       | Order execution / API / network error      |

## Assumptions

- The bot targets **USDT-M Futures Testnet** only (not Spot or Coin-M).
- LIMIT orders use `GTC` (Good-Till-Cancelled) time-in-force by default.
- The user has already created a Binance Futures Testnet account and API key.
- Quantity/price precision (step size, tick size) is enforced by Binance
  itself; the bot surfaces those errors with a friendly message rather than
  duplicating Binance's exchange-info filter rules client-side.

## Known Limitations

- Only MARKET and LIMIT order types are supported (no OCO, trailing stop, etc.)
- Time-in-force for LIMIT orders is fixed to GTC and not exposed as a CLI flag
- No position/order cancellation or account balance query commands are included
- Single-order-per-invocation design (no batch order submission)

## Future Improvements

- Add `--time-in-force` flag (GTC / IOC / FOK) for LIMIT orders
- Add STOP-LIMIT and OCO order support
- Add a `--dry-run` flag that validates and prints the summary without
  contacting Binance at all
- Add an interactive menu mode for placing multiple orders in one session
- Add unit tests with `pytest` and a mocked Binance client
- Add account balance / open orders / order cancellation subcommands
