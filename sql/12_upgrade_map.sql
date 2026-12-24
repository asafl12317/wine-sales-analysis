-- 12_upgrade_map.sql : for each wine type sold at 20-30 ILS, which product to offer at 30-40 ILS
--
-- For reading only. The input is a customer-level export with cost data that is NOT in this repo.
-- The anonymized result is in output/upgrade_map.csv
-- Input wine_sales: product, customer_id, month, qty, revenue, profit, price_band,
--                   wine_type (color + sparkling + sweetness), sweetness_known (0/1)
WITH current_types AS (            -- what customers buy today at 20-30
  SELECT
    wine_type,
    SUM(qty)                          AS bottles,
    SUM(profit) / SUM(qty)            AS profit_per_bottle
  FROM wine_sales
  WHERE price_band = '2. 20-30'
  GROUP BY wine_type
),
offers AS (                        -- active products of the same type at 30-40
  SELECT
    wine_type,
    product,
    SUM(qty)                          AS bottles,
    SUM(profit) / SUM(qty)            AS profit_per_bottle
  FROM wine_sales
  WHERE price_band = '3. 30-40'
    AND sweetness_known = 1           -- never offer a wine when we are not sure what it is
  GROUP BY wine_type, product
  HAVING SUM(qty) >= 100                                                   -- a real seller
     AND SUM(CASE WHEN month >= '2026-10' THEN qty ELSE 0 END) > 0         -- still being sold
),
ranked AS (                        -- keep offers that earn more per bottle, best seller first
  SELECT
    o.wine_type,
    o.product,
    ROW_NUMBER() OVER (PARTITION BY o.wine_type ORDER BY o.bottles DESC, o.product) AS choice
  FROM offers o
  JOIN current_types t ON t.wine_type = o.wine_type
  WHERE o.profit_per_bottle > t.profit_per_bottle
),
customers AS (                     -- bottles per customer and type, in each of the two bands
  SELECT
    wine_type,
    customer_id,
    SUM(CASE WHEN price_band = '2. 20-30' THEN qty ELSE 0 END) AS low,
    SUM(CASE WHEN price_band = '3. 30-40' THEN qty ELSE 0 END) AS high
  FROM wine_sales
  GROUP BY wine_type, customer_id
),
reach AS (                         -- customers who buy the type at 20-30 but not yet at 30-40
  SELECT wine_type, ROUND(100.0 * SUM(high <= 0) / COUNT(*)) AS pct_customers_without_30_40
  FROM customers
  WHERE low > 0
  GROUP BY wine_type
)
SELECT
  t.wine_type,
  ROUND(100.0 * t.bottles / SUM(t.bottles) OVER (), 1)       AS pct_of_20_30_bottles,
  CASE WHEN r.product IS NULL THEN 'no' ELSE 'yes' END       AS step_up_exists,
  c.pct_customers_without_30_40
FROM current_types t
LEFT JOIN ranked r ON r.wine_type = t.wine_type AND r.choice = 1
LEFT JOIN reach  c ON c.wine_type = t.wine_type
ORDER BY t.bottles DESC;
