import unittest

from trading_bot.bot.orders import OrderService


class TestOrderService(unittest.TestCase):
    def test_avg_price_from_response_field(self) -> None:
        payload = {"avgPrice": "64000.10"}
        self.assertEqual(OrderService._compute_avg_price(payload), "64000.10")

    def test_avg_price_computed_from_cum_quote(self) -> None:
        payload = {"avgPrice": "0.00000", "executedQty": "2", "cumQuote": "10"}
        self.assertEqual(OrderService._compute_avg_price(payload), "5")

    def test_avg_price_none_when_not_available(self) -> None:
        payload = {"executedQty": "0", "cumQuote": "0"}
        self.assertIsNone(OrderService._compute_avg_price(payload))


if __name__ == "__main__":
    unittest.main()
