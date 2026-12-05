SELECT cu.segment, cu.country, COUNT(*) AS churned
FROM customers cu
WHERE cu.id IN (SELECT s.customer_id FROM sales s WHERE s.date_key <= 20251231)
  AND cu.id NOT IN (SELECT s.customer_id FROM sales s WHERE s.date_key >= 20261001)
GROUP BY cu.segment, cu.country
ORDER BY cu.segment, cu.country
