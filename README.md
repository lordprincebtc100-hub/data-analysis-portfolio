# Festus Irenesale · Data analysis portfolio

I use SQL, Python, Excel, and Power BI to explore business questions and communicate findings. This portfolio opens with a small SQL case study you can reproduce in SQLite.

## Sales performance | Why did revenue fall?

**February revenue fell 10% even though order volume grew 50%.** A lower average order value explains the gap in this fictional sales dataset.

| Metric | January | February | Change |
| --- | ---: | ---: | ---: |
| Completed orders | 4 | 6 | +50% |
| Revenue | $400 | $360 | −10% |
| Average order value | $100 | $60 | −40% |

### What I would investigate

At January’s average order value, six orders would have generated $600. The two additional orders contributed $200 at that rate. The $40 drop in average value across six orders offset that gain by $240, leaving a $40 decline.

Before changing prices, I would compare units per order, product mix, and discounts across months. The order totals alone cannot distinguish those explanations. Ten fictional orders illustrate the calculation and provide no basis for a sales forecast.

### Reproduce the analysis

Paste the entire query into SQLite. It defines one row per order in US dollars and requires no imported tables. Cancelled orders are excluded before calculating all three metrics.

```sql
WITH orders(order_id, ordered_on, status, amount_usd) AS (
  VALUES
    (1, '2025-01-03', 'completed', 120),
    (2, '2025-01-08', 'completed',  80),
    (3, '2025-01-15', 'completed', 110),
    (4, '2025-01-24', 'completed',  90),
    (5, '2025-02-01', 'completed',  50),
    (6, '2025-02-05', 'completed',  70),
    (7, '2025-02-10', 'completed',  40),
    (8, '2025-02-14', 'completed',  80),
    (9, '2025-02-19', 'completed',  55),
    (10,'2025-02-25', 'completed',  65),
    (11,'2025-02-26', 'cancelled', 100)
)
SELECT substr(ordered_on, 1, 7) AS month,
       COUNT(*) AS completed_orders,
       SUM(amount_usd) AS revenue_usd,
       ROUND(AVG(amount_usd), 2) AS average_order_usd
FROM orders
WHERE status = 'completed'
GROUP BY substr(ordered_on, 1, 7)
ORDER BY month;
```

**Quality check** · Removing the status filter raises February revenue to $460. Counting the cancelled order would reverse the conclusion.
