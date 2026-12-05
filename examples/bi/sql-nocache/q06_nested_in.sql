SELECT r.name AS region, COUNT(*) AS sales, SUM(s.amount_cents) AS revenue_cents
FROM sales s
JOIN stores st ON st.id = s.store_id
JOIN regions r ON r.id = st.region_id
WHERE s.id <> :{$rand(-2000000000,-1)} AND s.product_id IN (SELECT p.id FROM products p
                       WHERE p.category_id IN (SELECT c.id FROM categories c WHERE c.dept = 'Electronics'))
  AND s.customer_id IN (SELECT cu.id FROM customers cu WHERE cu.signup_year >= 2022)
GROUP BY r.name
ORDER BY r.name
