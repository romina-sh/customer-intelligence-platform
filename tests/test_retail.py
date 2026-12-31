import unittest
from src.build import analyze, segment, demo


class TestRetail(unittest.TestCase):
    def test_orders(self):
        row = next(demo())
        data = analyze([row, row, dict(row, Quantity="-1"), dict(row, Invoice="C1")])
        self.assertEqual(data["excluded"], 2)
        self.assertEqual(data["rows"][0]["orders"], 1)
        self.assertAlmostEqual(data["rows"][0]["sales"], 2*float(row["Price"])*int(row["Quantity"]))

    def test_groups(self):
        self.assertEqual(segment(90, 5, 1000), "Champions")
        self.assertEqual(segment(91, 5, 1000), "At risk")
        self.assertEqual(segment(91, 2, 500), "Dormant")
        self.assertEqual(segment(20, 2, 500), "Returning")
        self.assertEqual(segment(20, 1, 500), "One order")

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze([])
