SELECT cu.segment, cu.country, COUNT(*) AS churned
FROM customers cu
WHERE EXISTS (SELECT 1 FROM sales s WHERE s.id <> :{$rand(-2000000000,-1)} AND s.customer_id = cu.id AND s.date_key <= 20251231)
  AND NOT EXISTS (SELECT 1 FROM sales s WHERE s.id <> :{$rand(-2000000000,-1)} AND s.customer_id = cu.id AND s.date_key >= 20261001)
GROUP BY cu.segment, cu.country
ORDER BY cu.segment, cu.country
