import unittest

from trading_bot.bot.validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)


class TestValidators(unittest.TestCase):
    def test_symbol_normalization(self) -> None:
        self.assertEqual(validate_symbol(" btcusdt "), "BTCUSDT")

    def test_invalid_side(self) -> None:
        with self.assertRaises(ValidationError):
            validate_side("hold")

    def test_invalid_order_type(self) -> None:
        with self.assertRaises(ValidationError):
            validate_order_type("STOP")

    def test_quantity_and_price_validation(self) -> None:
        self.assertEqual(validate_quantity("0.001"), "0.001")
        self.assertEqual(validate_price("80000"), "80000")

        with self.assertRaises(ValidationError):
            validate_quantity("0")

        with self.assertRaises(ValidationError):
            validate_price("abc")


if __name__ == "__main__":
    unittest.main()
