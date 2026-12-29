import unittest
from pathlib import Path
from net_sales import reconcile


class Sales(unittest.TestCase):
    def setUp(self):
        self.lines = Path(__file__).with_name("sample_orders.csv").read_text().splitlines()

    def test_reconcile(self):
        rows = reconcile(self.lines)
        self.assertEqual([r["net_cents"] for r in rows], [8500, 0, 7500])
        self.assertEqual(rows[-1]["cancelled_cents"], 7000)

    def test_reject_bad_rows(self):
        for row in (self.lines[1], "B,2026-02-29,Web,completed,1,0",
                    "B,2026-02-01,Web,completed,1,2", "B,2026-02-01,Web,cancelled,5,1"):
            with self.assertRaises(ValueError):
                reconcile(self.lines + [row])
