SELECT p.brand, d.is_weekend, COUNT(*) AS sales, SUM(s.quantity) AS units, SUM(s.amount_cents) AS revenue_cents,
       SUM(s.amount_cents - s.cost_cents) AS margin_cents, MAX(s.quantity) AS max_qty
FROM sales s
JOIN products p ON p.id = s.product_id
JOIN days d ON d.date_key = s.date_key
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY p.brand, d.is_weekend
HAVING SUM(s.amount_cents) > 0
ORDER BY p.brand, d.is_weekend
