from decimal import Decimal, InvalidOperation


class ValidationError(ValueError):
    """Raised when CLI inputs are invalid."""


def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.strip():
        raise ValidationError("symbol is required")
    return symbol.strip().upper()


def validate_side(side: str) -> str:
    value = (side or "").strip().upper()
    if value not in {"BUY", "SELL"}:
        raise ValidationError("side must be BUY or SELL")
    return value


def validate_order_type(order_type: str) -> str:
    value = (order_type or "").strip().upper()
    if value not in {"MARKET", "LIMIT"}:
        raise ValidationError("order type must be MARKET or LIMIT")
    return value


def _to_positive_decimal(field: str, raw_value: str) -> str:
    try:
        value = Decimal(str(raw_value))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"{field} must be a valid number") from None

    if value <= 0:
        raise ValidationError(f"{field} must be greater than zero")

    return format(value, "f")


def validate_quantity(quantity: str) -> str:
    return _to_positive_decimal("quantity", quantity)


def validate_price(price: str) -> str:
    return _to_positive_decimal("price", price)
