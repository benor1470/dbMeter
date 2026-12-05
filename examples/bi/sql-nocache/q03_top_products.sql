SELECT p.id AS product_id, p.brand, c.name AS category, COUNT(*) AS sales, SUM(s.quantity) AS units,
       SUM(s.amount_cents) AS revenue_cents, COUNT(DISTINCT s.customer_id) AS customers,
       COUNT(DISTINCT s.store_id) AS stores
FROM sales s
JOIN products p ON p.id = s.product_id
JOIN categories c ON c.id = p.category_id
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY p.id, p.brand, c.name
HAVING COUNT(*) >= 900
ORDER BY SUM(s.amount_cents) DESC, p.id
LIMIT 25
