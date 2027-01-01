# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import unittest

from pay import CHARGES, charge, reset_state


class CheckoutSafetyTest(unittest.TestCase):
    def setUp(self):
        reset_state()

    def test_retry_with_same_key_does_not_double_charge(self):
        first = charge("order-1", 500, "key-1")
        second = charge("order-1", 500, "key-1")
        self.assertEqual(first, second)
        self.assertEqual(len(CHARGES), 1)

    def test_same_key_different_amount_rejected(self):
        charge("order-1", 500, "key-1")
        with self.assertRaises(ValueError):
            charge("order-1", 700, "key-1")
        self.assertEqual(len(CHARGES), 1)

    def test_zero_amount_rejected(self):
        with self.assertRaises(ValueError):
            charge("order-1", 0, "key-2")
        self.assertEqual(CHARGES, {})


if __name__ == "__main__":
    unittest.main()
