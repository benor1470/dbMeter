CREATE TABLE regions (id INT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE stores (id INT PRIMARY KEY, region_id INT NOT NULL, name TEXT NOT NULL, size_class TEXT NOT NULL);
CREATE TABLE categories (id INT PRIMARY KEY, name TEXT NOT NULL, dept TEXT NOT NULL);
CREATE TABLE products (id INT PRIMARY KEY, category_id INT NOT NULL, brand TEXT NOT NULL, unit_price_cents INT NOT NULL,
  unit_cost_cents INT NOT NULL, launch_year INT NOT NULL);
CREATE TABLE customers (id INT PRIMARY KEY, segment TEXT NOT NULL, country TEXT NOT NULL, signup_year INT NOT NULL);
CREATE TABLE days (date_key INT PRIMARY KEY, yr INT NOT NULL, qtr INT NOT NULL, mon INT NOT NULL, dow INT NOT NULL,
  is_weekend INT NOT NULL);
CREATE TABLE sales (id BIGINT PRIMARY KEY, date_key INT NOT NULL, store_id INT NOT NULL, product_id INT NOT NULL,
  customer_id INT NOT NULL, quantity INT NOT NULL, discount_pct INT NOT NULL, amount_cents BIGINT NOT NULL,
  cost_cents BIGINT NOT NULL);
CREATE TABLE accounts (id INT PRIMARY KEY, bal_cents BIGINT NOT NULL);
