-- 11_color_same_price.sql : is the color gap only a price gap?
-- Same comparison, but only inside one price band (20-30 ILS)
SELECT
  f.color,
  COUNT(*)                                                 AS products,
  SUM(p.class_bottles = 'A')                               AS products_a,
  ROUND(100.0 * SUM(p.class_bottles = 'A') / COUNT(*), 1)  AS pct_that_are_a
FROM product_class p
JOIN product_features f ON f.product = p.product
WHERE f.category <> 'not wine'
  AND p.price_band = '2. 20-30'
GROUP BY f.color
ORDER BY products DESC;
