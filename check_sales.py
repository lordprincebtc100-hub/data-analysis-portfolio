from pathlib import Path
import sqlite3

query = Path(__file__).with_name("sales.sql").read_text(encoding="utf-8")
db = sqlite3.connect(":memory:")
expected = [("2025-01", 4, 400, 100.0), ("2025-02", 6, 360, 60.0)]
cases = [
    ("Completed", query, expected),
    ("All orders", query.replace("WHERE status = 'completed'", ""),
     [expected[0], ("2025-02", 7, 460, 65.71)]),
]
for label, sql, target in cases:
    rows = db.execute(sql).fetchall()
    if rows != target:
        raise ValueError(f"{label} expected {target}, got {rows}")
    change = rows[1][2] / rows[0][2] - 1
    print(f"{label} {change:+.0%}")
db.close()
