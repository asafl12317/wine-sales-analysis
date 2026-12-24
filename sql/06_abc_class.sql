-- 06_abc_class.sql : ABC class for every product, by bottles and by revenue
-- Rule: look at the cumulative share BEFORE the product.
--   below 80% -> A, below 95% -> B, the rest -> C
--   so the product that crosses the 80% line is still in A
-- Ties: many products sold the same quantity, so the product code is a second sort key.
--   ROWS UNBOUNDED PRECEDING adds one row at a time instead of adding tied rows together.
DROP VIEW IF EXISTS product_class;

CREATE VIEW product_class AS
WITH running AS (
  SELECT
    brand, product, qty, avg_price, revenue,
    SUM(qty)     OVER (ORDER BY qty DESC, product     ROWS UNBOUNDED PRECEDING) AS run_qty,
    SUM(revenue) OVER (ORDER BY revenue DESC, product ROWS UNBOUNDED PRECEDING) AS run_revenue,
    SUM(qty)     OVER () AS total_qty,
    SUM(revenue) OVER () AS total_revenue
  FROM sales_clean
)
SELECT
  brand, product, qty, avg_price, revenue,
  CASE WHEN avg_price < 20 THEN '1. Under 20'
       WHEN avg_price < 30 THEN '2. 20-30'
       WHEN avg_price < 40 THEN '3. 30-40'
       WHEN avg_price < 50 THEN '4. 40-50'
       WHEN avg_price < 60 THEN '5. 50-60'
       ELSE '6. 60+' END                                    AS price_band,
  ROUND(100.0 * run_qty / total_qty, 2)                     AS cum_pct_bottles,
  CASE WHEN 1.0 * (run_qty - qty) / total_qty < 0.80 THEN 'A'
       WHEN 1.0 * (run_qty - qty) / total_qty < 0.95 THEN 'B'
       ELSE 'C' END                                         AS class_bottles,
  CASE WHEN (run_revenue - revenue) / total_revenue < 0.80 THEN 'A'
       WHEN (run_revenue - revenue) / total_revenue < 0.95 THEN 'B'
       ELSE 'C' END                                         AS class_revenue
FROM running;
