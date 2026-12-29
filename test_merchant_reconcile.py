import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from merchant_reconcile import reconcile

ROOT = Path(__file__).parent
ORDERS = (ROOT / "merchant_orders_demo.csv").read_text()
CONTROLS = (ROOT / "merchant_controls_demo.csv").read_text()
MATCHING = CONTROLS.replace("10000,2000,8000", "10000,2500,7500").replace(
    "2026-04,Store,GBP,1,500,0,500,0", "2026-03,Web,GBP,1,1300,0,1300,0"
)


def run(order_rows=ORDERS, control_rows=CONTROLS):
    return reconcile(io.StringIO(order_rows), io.StringIO(control_rows))


class MerchantReconciliationTests(unittest.TestCase):
    def test_exact_match(self):
        report = run(control_rows=MATCHING)
        self.assertEqual((report["matched_groups"], report["exception_groups"]), (4, 0))
        self.assertTrue(all(row["state"] == "matched" for row in report["groups"]))

    def test_refund_variance_and_missing_groups(self):
        report = run()
        self.assertEqual((report["matched_groups"], report["exception_groups"]), (2, 3))
        groups = {(r["month"], r["channel"]): r for r in report["groups"]}
        feb = groups[("2026-02", "Web")]
        self.assertEqual(feb["mismatched_metrics"], ["refund_cents", "net_cents"])
        self.assertEqual(feb["difference_computed_minus_control"]["net_cents"], -500)
        self.assertEqual(feb["computed"]["cancelled_cents"], 7000)
        self.assertIsNone(groups[("2026-03", "Web")]["control"])
        self.assertEqual(groups[("2026-03", "Web")]["state"], "missing_control_group")
        self.assertIsNone(groups[("2026-04", "Store")]["computed"])
        self.assertEqual(groups[("2026-04", "Store")]["state"], "missing_orders_group")
        self.assertIsNone(groups[("2026-04", "Store")]["difference_computed_minus_control"])
        self.assertEqual(groups[("2026-02", "Store")]["computed"]["net_cents"], 0)
        self.assertNotIn("Demo-1", json.dumps(report))

    def test_reject_pii_extra_column_and_bad_order_reference(self):
        cases = (
            ORDERS.replace("refund_cents\n", "refund_cents,email\n"),
            ORDERS.replace("Demo-1", "someone@example.invalid"),
            ORDERS.replace("Demo-1", "with space"),
        )
        for orders in cases:
            with self.subTest(case=orders), self.assertRaises(ValueError):
                run(order_rows=orders)

    def test_reject_duplicate_or_bad_order_rows(self):
        cases = (
            ORDERS + ORDERS.splitlines()[1] + "\n",
            ORDERS.replace("2026-02-01", "2026-02-30"),
            ORDERS.replace("7000,0", "7000,1"),
            ORDERS.replace("10000,2500", "10000,10001"),
        )
        for orders in cases:
            with self.subTest(case=orders), self.assertRaises(ValueError):
                run(order_rows=orders)

    def test_reject_mixed_or_inconsistent_currency(self):
        with self.assertRaises(ValueError):
            run(order_rows=ORDERS.replace("Web,GBP,completed,8500", "Web,USD,completed,8500"))
        with self.assertRaises(ValueError):
            run(control_rows=CONTROLS.replace("GBP", "USD"))

    def test_control_validation(self):
        cases = (
            CONTROLS + CONTROLS.splitlines()[1] + "\n",
            CONTROLS.replace("2026-04", "2026-13"),
            CONTROLS.replace("10000,2000,8000", "10000,2000,7999"),
            CONTROLS.replace("10000,2000,8000", "10000,11000,0"),
            CONTROLS.replace("8500,0,8500", "8500,-1,8501"),
            CONTROLS.splitlines()[0] + "\n",
            CONTROLS.replace("cancelled_cents\n", "cancelled_cents,customer\n"),
        )
        for controls in cases:
            with self.subTest(case=controls), self.assertRaises(ValueError):
                run(control_rows=controls)

    def test_cli_exit_codes_and_synthetic_notice(self):
        script = ROOT / "merchant_reconcile.py"
        demo = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
        self.assertEqual(demo.returncode, 1)
        self.assertTrue(json.loads(demo.stdout)["synthetic_demo"])
        with tempfile.TemporaryDirectory() as tmp:
            order_path, control_path = Path(tmp) / "orders.csv", Path(tmp) / "controls.csv"
            order_path.write_text(ORDERS)
            control_path.write_text(MATCHING)
            arguments = [sys.executable, str(script), "--orders", str(order_path),
                         "--controls", str(control_path)]
            valid = subprocess.run(arguments, capture_output=True, text=True)
            self.assertEqual(valid.returncode, 0)
            self.assertFalse(json.loads(valid.stdout)["synthetic_demo"])
            control_path.write_text("bad header\n")
            invalid = subprocess.run(arguments, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertFalse(invalid.stdout)
            incomplete = subprocess.run(arguments[:4], capture_output=True, text=True)
            self.assertEqual(incomplete.returncode, 2)


if __name__ == "__main__":
    unittest.main()
