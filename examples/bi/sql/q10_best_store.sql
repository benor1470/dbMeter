WITH ss AS (
    SELECT s.store_id, SUM(s.amount_cents) AS revenue
    FROM sales s
    GROUP BY s.store_id
)
SELECT r.name AS region, st.id AS store_id, ss.revenue AS revenue_cents
FROM ss
JOIN stores st ON st.id = ss.store_id
JOIN regions r ON r.id = st.region_id
WHERE ss.revenue = (SELECT MAX(ss2.revenue)
                    FROM ss ss2
                    JOIN stores st2 ON st2.id = ss2.store_id
                    WHERE st2.region_id = st.region_id)
ORDER BY r.name
