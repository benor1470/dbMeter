SELECT g.region, g.category, COALESCE(x.sales, 0) AS sales, COALESCE(x.revenue_cents, 0) AS revenue_cents
FROM (SELECT r.id AS rid, r.name AS region, c.id AS cid, c.name AS category
      FROM regions r CROSS JOIN categories c) g
LEFT JOIN (SELECT st.region_id, p.category_id, COUNT(*) AS sales, SUM(s.amount_cents) AS revenue_cents
           FROM sales s
           JOIN stores st ON st.id = s.store_id
           JOIN products p ON p.id = s.product_id
           WHERE s.id <> :{$rand(-2000000000,-1)} AND s.date_key = 20261224 AND s.discount_pct = 25 AND s.quantity = 7
           GROUP BY st.region_id, p.category_id) x
       ON x.region_id = g.rid AND x.category_id = g.cid
ORDER BY g.region, g.category
