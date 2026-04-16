from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Optional

from .client import BinanceFuturesClient


class OrderService:
    def __init__(self, client: BinanceFuturesClient) -> None:
        self.client = client

    @staticmethod
    def _compute_avg_price(order_response: Dict[str, Any]) -> Optional[str]:
        avg_price = order_response.get("avgPrice")
        if avg_price and avg_price != "0.00000":
            return str(avg_price)

        executed_qty = order_response.get("executedQty")
        cum_quote = order_response.get("cumQuote")
        if not executed_qty or not cum_quote:
            return None

        try:
            qty = Decimal(str(executed_qty))
            quote = Decimal(str(cum_quote))
            if qty == 0:
                return None
            return format(quote / qty, "f")
        except (InvalidOperation, ZeroDivisionError):
            return None

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
    ) -> Dict[str, Any]:
        response = self.client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        return {
            "orderId": response.get("orderId"),
            "status": response.get("status"),
            "executedQty": response.get("executedQty"),
            "avgPrice": self._compute_avg_price(response),
            "raw": response,
        }
