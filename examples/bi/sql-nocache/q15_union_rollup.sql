SELECT x.region, x.segment, x.sales, x.revenue_cents
FROM (SELECT r.name AS region, cu.segment AS segment, COUNT(*) AS sales, SUM(s.amount_cents) AS revenue_cents
      FROM sales s
      JOIN stores st ON st.id = s.store_id
      JOIN regions r ON r.id = st.region_id
      JOIN customers cu ON cu.id = s.customer_id
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY r.name, cu.segment
      UNION ALL
      SELECT r.name, 'ALL', COUNT(*), SUM(s.amount_cents)
      FROM sales s
      JOIN stores st ON st.id = s.store_id
      JOIN regions r ON r.id = st.region_id
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY r.name
      UNION ALL
      SELECT 'ALL', 'ALL', COUNT(*), SUM(s.amount_cents)
      FROM sales s
WHERE s.id <> :{$rand(-2000000000,-1)}) x
ORDER BY x.region, x.segment
