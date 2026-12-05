SELECT c.name AS category, c.dept,
       SUM(CASE WHEN d.qtr = 1 THEN s.amount_cents ELSE 0 END) AS q1_cents,
       SUM(CASE WHEN d.qtr = 2 THEN s.amount_cents ELSE 0 END) AS q2_cents,
       SUM(CASE WHEN d.qtr = 3 THEN s.amount_cents ELSE 0 END) AS q3_cents,
       SUM(CASE WHEN d.qtr = 4 THEN s.amount_cents ELSE 0 END) AS q4_cents,
       SUM(s.amount_cents) AS total_cents,
       COUNT(DISTINCT s.customer_id) AS customers
FROM sales s
JOIN days d ON d.date_key = s.date_key
JOIN products p ON p.id = s.product_id
JOIN categories c ON c.id = p.category_id
WHERE s.id <> :{$rand(-2000000000,-1)} AND d.yr = 2026
GROUP BY c.name, c.dept
ORDER BY c.name
