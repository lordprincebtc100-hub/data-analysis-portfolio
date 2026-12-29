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
