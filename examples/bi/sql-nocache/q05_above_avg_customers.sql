SELECT cu.segment, COUNT(*) AS customers, SUM(t.total) AS revenue_cents, MAX(t.total) AS top_total
FROM (
    SELECT s.customer_id, SUM(s.amount_cents) AS total
    FROM sales s
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY s.customer_id
) t
JOIN customers cu ON cu.id = t.customer_id
WHERE t.total > (SELECT AVG(t2.total) FROM (
    SELECT s.customer_id, SUM(s.amount_cents) AS total
    FROM sales s
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY s.customer_id
) t2)
GROUP BY cu.segment
ORDER BY cu.segment
