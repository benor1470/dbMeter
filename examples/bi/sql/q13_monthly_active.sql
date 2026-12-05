SELECT d.yr, d.mon, COUNT(*) AS sales, COUNT(DISTINCT s.customer_id) AS active_customers,
       COUNT(DISTINCT s.product_id) AS products_sold, COUNT(DISTINCT s.store_id) AS stores
FROM sales s
JOIN days d ON d.date_key = s.date_key
GROUP BY d.yr, d.mon
ORDER BY d.yr, d.mon
