WITH t AS (
    SELECT s.customer_id, SUM(s.amount_cents) AS total
    FROM sales s
    GROUP BY s.customer_id
)
SELECT cu.segment, COUNT(*) AS customers, SUM(t.total) AS revenue_cents, MAX(t.total) AS top_total
FROM t
JOIN customers cu ON cu.id = t.customer_id
WHERE t.total > (SELECT AVG(t2.total) FROM t t2)
GROUP BY cu.segment
ORDER BY cu.segment
