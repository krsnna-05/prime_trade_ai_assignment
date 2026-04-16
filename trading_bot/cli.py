import argparse
import os
import sys
from typing import Optional

from bot.client import BinanceAPIError, BinanceFuturesClient, NetworkError
from bot.logging_config import configure_logging
from bot.orders import OrderService
from bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET/LIMIT orders on Binance Futures Testnet"
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Limit price (required for LIMIT)")

    parser.add_argument("--key", help="Binance API key (or BINANCE_API_KEY)")
    parser.add_argument("--secret", help="Binance API secret (or BINANCE_API_SECRET)")
    parser.add_argument(
        "--base-url",
        default="https://testnet.binancefuture.com",
        help="Binance Futures base URL",
    )
    parser.add_argument("--recv-window", type=int, default=5000, help="Request recvWindow")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds")
    parser.add_argument("--log-file", default="logs/trading_bot.log", help="Log file path")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and print request only, without API call",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip interactive confirmation before sending the order",
    )
    return parser


def _print_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
) -> None:
    print("Order Request Summary")
    print(f"  symbol      : {symbol}")
    print(f"  side        : {side}")
    print(f"  order_type  : {order_type}")
    print(f"  quantity    : {quantity}")
    if order_type == "LIMIT":
        print(f"  price       : {price}")


def _confirm_order() -> bool:
    answer = input("\nProceed with order placement? [y/N]: ").strip().lower()
    return answer in {"y", "yes"}


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logger = configure_logging(args.log_file)

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)

        price = None
        if order_type == "LIMIT":
            if args.price is None:
                raise ValidationError("price is required for LIMIT orders")
            price = validate_price(args.price)
        elif args.price is not None:
            raise ValidationError("price must not be provided for MARKET orders")

        api_key = args.key or os.getenv("BINANCE_API_KEY")
        api_secret = args.secret or os.getenv("BINANCE_API_SECRET")
        if not args.dry_run and (not api_key or not api_secret):
            raise ValidationError(
                "API credentials are required (use --key/--secret or env vars)"
            )

        _print_summary(symbol, side, order_type, quantity, price)

        if args.dry_run:
            print("\nSuccess: dry-run validation passed, no order was sent.")
            return 0

        if not args.yes and not _confirm_order():
            print("\nCancelled: order was not sent.")
            return 0

        client = BinanceFuturesClient(
            api_key=api_key,
            api_secret=api_secret,
            base_url=args.base_url,
            recv_window=args.recv_window,
            timeout=args.timeout,
            logger=logger,
        )
        service = OrderService(client)
        result = service.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        print("\nOrder Response")
        print(f"  orderId     : {result.get('orderId')}")
        print(f"  status      : {result.get('status')}")
        print(f"  executedQty : {result.get('executedQty')}")
        print(f"  avgPrice    : {result.get('avgPrice') or 'N/A'}")
        print("\nSuccess: order placed successfully.")
        return 0

    except ValidationError as exc:
        logger.error("validation_error=%s", exc)
        print(f"Failure: validation error - {exc}", file=sys.stderr)
        return 2
    except (BinanceAPIError, NetworkError) as exc:
        logger.error("api_or_network_error=%s", exc)
        print(f"Failure: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("unexpected_error")
        print(f"Failure: unexpected error - {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
