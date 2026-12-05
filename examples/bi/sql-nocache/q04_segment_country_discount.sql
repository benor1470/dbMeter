SELECT cu.segment, cu.country,
       CASE WHEN s.discount_pct = 0 THEN 'none' WHEN s.discount_pct <= 10 THEN 'low' ELSE 'high' END AS discount_band,
       COUNT(*) AS sales, SUM(s.amount_cents) AS revenue_cents, SUM(s.quantity) AS units
FROM sales s
JOIN customers cu ON cu.id = s.customer_id
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY cu.segment, cu.country,
         CASE WHEN s.discount_pct = 0 THEN 'none' WHEN s.discount_pct <= 10 THEN 'low' ELSE 'high' END
ORDER BY cu.segment, cu.country, discount_band
