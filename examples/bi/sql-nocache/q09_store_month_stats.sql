SELECT r.name AS region, COUNT(*) AS store_months, MIN(sm.revenue) AS min_month, MAX(sm.revenue) AS max_month,
       SUM(sm.revenue) AS revenue_cents,
       SUM(CASE WHEN sm.revenue >= 10000000 THEN 1 ELSE 0 END) AS strong_months
FROM (
    SELECT s.store_id, d.yr, d.mon, SUM(s.amount_cents) AS revenue
    FROM sales s
    JOIN days d ON d.date_key = s.date_key
WHERE s.id <> :{$rand(-2000000000,-1)}
GROUP BY s.store_id, d.yr, d.mon
) sm
JOIN stores st ON st.id = sm.store_id
JOIN regions r ON r.id = st.region_id
GROUP BY r.name
ORDER BY r.name
