-- 08_abc_by_price_band.sql : where the A and C products sit on the price ladder
SELECT
  price_band,
  COUNT(*)                                                 AS products,
  SUM(class_bottles = 'A')                                 AS products_a,
  SUM(class_bottles = 'B')                                 AS products_b,
  SUM(class_bottles = 'C')                                 AS products_c,
  ROUND(100.0 * SUM(class_bottles = 'C') / COUNT(*), 1)    AS pct_that_are_c
FROM product_class
GROUP BY price_band
ORDER BY price_band;
