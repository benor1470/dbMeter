SELECT c.name AS category, COUNT(*) AS sales, SUM(s.amount_cents) AS revenue_cents
FROM sales s
JOIN products p ON p.id = s.product_id
JOIN categories c ON c.id = p.category_id
WHERE s.store_id = :{store_id:int}
GROUP BY c.name
ORDER BY c.name
