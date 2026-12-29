"""Reconcile a single-currency order snapshot by order month and channel."""
import csv
import json
import re
import sqlite3
import sys
from datetime import date

FIELDS = ["id", "order_date", "channel", "status", "gross_cents", "refund_cents"]
QUERY = """
SELECT substr(ordered,1,7), channel,
       COUNT(*) FILTER (WHERE status='completed'),
       SUM(CASE WHEN status='completed' THEN gross ELSE 0 END),
       SUM(refund),
       SUM(CASE WHEN status='completed' THEN gross-refund ELSE 0 END),
       SUM(CASE WHEN status='cancelled' THEN gross ELSE 0 END)
FROM orders GROUP BY 1,2 ORDER BY 1,2
"""


def reconcile(source):
    raw = csv.reader(source, strict=True)
    if next(raw, None) != FIELDS:
        raise ValueError("Unexpected header")
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE orders (id TEXT PRIMARY KEY, ordered, channel, status, gross, refund)")
        for line, row in enumerate(raw, 2):
            try:
                key, ordered, channel, status, gross, refund = row
                if not key.strip() or not channel.strip() or key != key.strip() or channel != channel.strip():
                    raise ValueError
                if date.fromisoformat(ordered).isoformat() != ordered or status not in ('completed', 'cancelled'):
                    raise ValueError
                if not all(re.fullmatch(r'[0-9]{1,12}', value) for value in (gross, refund)):
                    raise ValueError
                if int(refund) > int(gross) or (status == 'cancelled' and int(refund)):
                    raise ValueError
                db.execute("INSERT INTO orders VALUES (?,?,?,?,?,?)",
                           (key, ordered, channel, status, int(gross), int(refund)))
            except (ValueError, sqlite3.IntegrityError) as exc:
                raise ValueError(f"Invalid or duplicate order at record {line}") from exc
        names = ('month', 'channel', 'completed', 'gross_cents', 'refund_cents', 'net_cents', 'cancelled_cents')
        result = [dict(zip(names, row)) for row in db.execute(QUERY)]
        if not result:
            raise ValueError("Missing orders")
        return result
    finally:
        db.close()


if __name__ == "__main__":
    try:
        print(json.dumps(reconcile(sys.stdin), indent=2))
    except (ValueError, csv.Error, sqlite3.Error) as exc:
        sys.exit(str(exc))
