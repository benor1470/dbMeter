SELECT 'categories' AS tbl, COUNT(*) AS row_count, SUM(id) AS sum_id, COUNT(DISTINCT dept) AS distinct_text, MIN(dept) AS min_text, MAX(dept) AS max_text FROM categories
UNION ALL SELECT 'customers', COUNT(*), SUM(id), COUNT(DISTINCT country), MIN(country), MAX(country) FROM customers
UNION ALL SELECT 'products', COUNT(*), SUM(id), COUNT(DISTINCT brand), MIN(brand), MAX(brand) FROM products
UNION ALL SELECT 'regions', COUNT(*), SUM(id), COUNT(DISTINCT name), MIN(name), MAX(name) FROM regions
UNION ALL SELECT 'stores', COUNT(*), SUM(id), COUNT(DISTINCT size_class), MIN(size_class), MAX(size_class) FROM stores
