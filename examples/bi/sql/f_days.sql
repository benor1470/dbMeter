SELECT COUNT(*) AS row_count, SUM(date_key) AS sum_date_key, MIN(date_key) AS min_date_key, MAX(date_key) AS max_date_key
FROM days
