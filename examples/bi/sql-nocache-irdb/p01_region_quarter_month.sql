SELECT r.name AS region, d.yr, d.qtr, COUNT(*) AS sales, SUM(s.quantity) AS units,
       SUM(s.amount_cents) AS revenue_cents, SUM(s.amount_cents - s.cost_cents) AS margin_cents,
       MIN(s.amount_cents) AS min_sale, MAX(s.amount_cents) AS max_sale
FROM sales s
JOIN days d ON d.date_key = s.date_key
JOIN stores st ON st.id = s.store_id
JOIN regions r ON r.id = st.region_id
WHERE s.id <> :{$rand(-2000000000,-1)} AND s.date_key BETWEEN :{d0:int} AND :{d1:int}
GROUP BY r.name, d.yr, d.qtr
ORDER BY r.name, d.yr, d.qtr
