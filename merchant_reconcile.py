"""Compare redacted, normalized order exports with independent monthly controls.

No network, credentials, personal customer fields, or order IDs in reports.
Default files are fictional. This is cohort sales reconciliation, not cash
settlement, tax, accounting certification, or an integration with a merchant.
"""
import argparse
import csv
import io
import json
import re
import sqlite3
import sys
from datetime import date
from pathlib import Path

from net_sales import FIELDS as NET_FIELDS, reconcile as net_sales_reconcile

ORDER_FIELDS = [
    "order_ref", "order_date", "channel", "currency", "status",
    "gross_cents", "refund_cents",
]
METRICS = ("completed", "gross_cents", "refund_cents", "net_cents", "cancelled_cents")
CONTROL_FIELDS = ["month", "channel", "currency", *METRICS]
MAX_ROWS = 100_000
ROOT = Path(__file__).parent


def rows(source, expected, label):
    reader = csv.reader(source, strict=True)
    if next(reader, None) != expected:
        raise ValueError(f"{label}: incorrect header; use only the documented columns")
    for record, row in enumerate(reader, 2):
        if record > MAX_ROWS + 1:
            raise ValueError(f"{label}: row limit exceeded")
        if len(row) != len(expected):
            raise ValueError(f"{label}: invalid record {record}")
        yield record, dict(zip(expected, row))


def channel_valid(value):
    return bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,39}", value)
                and value == value.strip())


def currency_valid(value):
    return bool(re.fullmatch(r"[A-Z]{3}", value))


def single_currency(previous, current, label):
    if not currency_valid(current) or (previous is not None and previous != current):
        raise ValueError(f"{label}: use one three-letter uppercase currency per reconciliation")
    return current


def read_orders(source):
    """Normalize explicit input columns into the existing validated net-sales engine."""
    normalized = io.StringIO(newline="")
    writer = csv.writer(normalized)
    writer.writerow(NET_FIELDS)
    currency = None
    for record, row in rows(source, ORDER_FIELDS, "Orders"):
        currency = single_currency(currency, row["currency"], "Orders")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", row["order_ref"]):
            raise ValueError(f"Orders: use a synthetic or redacted order reference at record {record}")
        if not channel_valid(row["channel"]):
            raise ValueError(f"Orders: invalid sales channel at record {record}")
        writer.writerow([row["order_ref"], row["order_date"], row["channel"],
                         row["status"], row["gross_cents"], row["refund_cents"]])
    if currency is None:
        raise ValueError("Orders: no rows")
    normalized.seek(0)
    computed = net_sales_reconcile(normalized)
    groups = {
        (row["month"], row["channel"]): {metric: row[metric] for metric in METRICS}
        for row in computed
    }
    return currency, groups


def valid_month(value):
    try:
        return bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}", value)) and date.fromisoformat(
            value + "-01").isoformat() == value + "-01"
    except ValueError:
        return False


def read_controls(source, expected_currency):
    """Treat the independently prepared control totals as claims, not ground truth."""
    controls = {}
    for record, row in rows(source, CONTROL_FIELDS, "Controls"):
        single_currency(expected_currency, row["currency"], "Controls")
        if not valid_month(row["month"]) or not channel_valid(row["channel"]):
            raise ValueError(f"Controls: invalid month or sales channel at record {record}")
        key = (row["month"], row["channel"])
        if key in controls:
            raise ValueError(f"Controls: duplicate group at record {record}")
        if not all(re.fullmatch(r"[0-9]{1,18}", row[metric]) for metric in METRICS):
            raise ValueError(f"Controls: use non-negative integer totals at record {record}")
        totals = {metric: int(row[metric]) for metric in METRICS}
        if totals["refund_cents"] > totals["gross_cents"] or (
            totals["net_cents"] != totals["gross_cents"] - totals["refund_cents"]
        ):
            raise ValueError(f"Controls: net must equal gross less refunds at record {record}")
        controls[key] = totals
    if not controls:
        raise ValueError("Controls: no rows")
    return controls


def reconcile(order_source, control_source):
    currency, computed = read_orders(order_source)
    controls = read_controls(control_source, currency)
    result = []
    for month, channel in sorted(computed.keys() | controls.keys()):
        key = (month, channel)
        actual, expected = computed.get(key), controls.get(key)
        if actual is None:
            state, delta, mismatches = "missing_orders_group", None, []
        elif expected is None:
            state, delta, mismatches = "missing_control_group", None, []
        else:
            delta = {metric: actual[metric] - expected[metric] for metric in METRICS}
            mismatches = [metric for metric, difference in delta.items() if difference]
            state = "variance" if mismatches else "matched"
        result.append({
            "month": month, "channel": channel, "state": state,
            "computed": actual, "control": expected,
            "difference_computed_minus_control": delta,
            "mismatched_metrics": mismatches,
        })
    exceptions = sum(row["state"] != "matched" for row in result)
    return {
        "currency": currency,
        "basis": (
            "Order-month cohorts: completed gross less cumulative refunds; "
            "cancelled value separate. No cash-settlement or accounting assertion."
        ),
        "matched_groups": len(result) - exceptions,
        "exception_groups": exceptions,
        "groups": result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--orders", type=Path, help="Normalized redacted order CSV")
    parser.add_argument("--controls", type=Path, help="Independent monthly control CSV")
    args = parser.parse_args()
    if (args.orders is None) != (args.controls is None):
        parser.error("Supply both --orders and --controls, or neither to use synthetic fixtures.")
    try:
        with (args.orders or ROOT / "merchant_orders_demo.csv").open(
            encoding="utf-8-sig", newline=""
        ) as orders, (args.controls or ROOT / "merchant_controls_demo.csv").open(
            encoding="utf-8-sig", newline=""
        ) as controls:
            report = reconcile(orders, controls)
        report["synthetic_demo"] = args.orders is None
        print(json.dumps(report, indent=2))
        return 1 if report["exception_groups"] else 0
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        print(f"Reconciliation input error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
