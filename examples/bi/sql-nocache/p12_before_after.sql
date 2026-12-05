SELECT c.name AS category, a.revenue_cents AS rev_before, b.revenue_cents AS rev_after,
       b.revenue_cents - a.revenue_cents AS change_cents
FROM categories c
JOIN (SELECT p.category_id, SUM(s.amount_cents) AS revenue_cents
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.id <> :{$rand(-2000000000,-1)} AND s.date_key < :{cut:int}
      GROUP BY p.category_id) a ON a.category_id = c.id
JOIN (SELECT p.category_id, SUM(s.amount_cents) AS revenue_cents
      FROM sales s JOIN products p ON p.id = s.product_id
      WHERE s.id <> :{$rand(-2000000000,-1)} AND s.date_key >= :{cut:int}
      GROUP BY p.category_id) b ON b.category_id = c.id
ORDER BY c.name
