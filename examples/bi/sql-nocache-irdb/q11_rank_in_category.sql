SELECT x.category, x.product_id, x.revenue_cents, x.rnk
FROM (SELECT c.name AS category, p.id AS product_id, SUM(s.amount_cents) AS revenue_cents,
             RANK() OVER (PARTITION BY c.name ORDER BY SUM(s.amount_cents) DESC) AS rnk
      FROM sales s
      JOIN products p ON p.id = s.product_id
      JOIN categories c ON c.id = p.category_id
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY c.name, p.id) x
WHERE x.rnk <= 3
ORDER BY x.category, x.rnk
