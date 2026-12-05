-- q10 without the CTE (IRDB cannot bind parameters inside one). Inlining the CTE as-is makes the correlated subquery
-- re-aggregate all sales once per store (81 s on PostgreSQL), so the region maximum is joined instead; same answer,
-- ties included.
SELECT r.name AS region, st.id AS store_id, ss.revenue AS revenue_cents
FROM (
    SELECT s.store_id, SUM(s.amount_cents) AS revenue
    FROM sales s
    GROUP BY s.store_id
) ss
JOIN stores st ON st.id = ss.store_id
JOIN regions r ON r.id = st.region_id
JOIN (
    SELECT st2.region_id, MAX(ss2.revenue) AS best
    FROM (
        SELECT s.store_id, SUM(s.amount_cents) AS revenue
        FROM sales s
        GROUP BY s.store_id
    ) ss2
    JOIN stores st2 ON st2.id = ss2.store_id
    GROUP BY st2.region_id
) m ON m.region_id = st.region_id AND m.best = ss.revenue
ORDER BY r.name
