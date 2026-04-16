# Python Developer Intern Assignment - Binance Futures Testnet Bot

This project implements a simplified trading bot for Binance Futures Testnet (USDT-M) using Python 3.

## Features

- Place MARKET and LIMIT orders
- Supports both BUY and SELL sides
- CLI input validation for symbol, side, type, quantity, and price
- Interactive confirmation before live order placement (with --yes to skip)
- Structured architecture with separate layers:
  - API client layer
  - order service layer
  - validators
  - CLI entry point
- Logging of requests, responses, and errors to file
- Robust exception handling for input errors, API failures, and network issues

## Project Structure

```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  cli.py
requirements.txt
README.md
```

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Set Binance Futures Testnet credentials (or pass via flags):

```bash
export BINANCE_API_KEY="your_key"
export BINANCE_API_SECRET="your_secret"
```

## Run Examples

### Dry Run (validation only)

```bash
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

### MARKET Order

```bash
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --log-file logs/market_order.log
```

### LIMIT Order

```bash
python trading_bot/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000 --log-file logs/limit_order.log
```

### Non-interactive mode (for scripts)

```bash
python trading_bot/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --yes
```

## Run Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

## Output

The CLI prints:

- order request summary
- response details: orderId, status, executedQty, avgPrice
- success/failure message

## Notes and Assumptions

- Base URL defaults to: https://testnet.binancefuture.com
- LIMIT orders use timeInForce=GTC
- Quantity/price precision must match symbol rules on Binance; API will return an error otherwise.
- Real order placement requires valid testnet API keys.

## Logs

- Runtime logs are written to the path passed by --log-file.
- Example logs are included under logs/ for one MARKET and one LIMIT order format.
