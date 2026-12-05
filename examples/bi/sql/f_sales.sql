SELECT COUNT(*) AS row_count, SUM(id) AS sum_id, SUM(date_key) AS sum_date_key, SUM(store_id) AS sum_store,
       SUM(product_id) AS sum_product
FROM sales
