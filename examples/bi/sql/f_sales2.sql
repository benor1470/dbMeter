SELECT SUM(customer_id) AS sum_customer, SUM(quantity) AS sum_qty, SUM(discount_pct) AS sum_disc,
       SUM(amount_cents) AS sum_amount, SUM(cost_cents) AS sum_cost
FROM sales
