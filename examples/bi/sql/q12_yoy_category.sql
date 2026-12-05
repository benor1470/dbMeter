SELECT c.name AS category, a.revenue_cents AS rev_2025, b.revenue_cents AS rev_2026,
       b.revenue_cents - a.revenue_cents AS change_cents
FROM categories c
JOIN (SELECT p.category_id, SUM(s.amount_cents) AS revenue_cents
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.date_key < 20260101
      GROUP BY p.category_id) a ON a.category_id = c.id
JOIN (SELECT p.category_id, SUM(s.amount_cents) AS revenue_cents
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.date_key >= 20260101
      GROUP BY p.category_id) b ON b.category_id = c.id
ORDER BY c.name
