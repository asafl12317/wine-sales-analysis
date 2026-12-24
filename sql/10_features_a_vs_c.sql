-- 10_features_a_vs_c.sql : what the best sellers have in common, compared with the tail
-- product_features comes from the product names (see scripts/extract_features_demo.py)
-- accessories and gift sets ("not wine") are left out
WITH wines AS (
  SELECT p.class_bottles, p.qty, f.color, f.sparkling
  FROM product_class p
  JOIN product_features f ON f.product = p.product
  WHERE f.category <> 'not wine'
),
long AS (
  SELECT 'color' AS feature, color AS value, class_bottles, qty FROM wines
  UNION ALL
  SELECT 'sparkling', sparkling, class_bottles, qty FROM wines
)
SELECT
  feature,
  value,
  COUNT(*) AS products,
  ROUND(100.0 * SUM(class_bottles = 'A') / SUM(SUM(class_bottles = 'A')) OVER (PARTITION BY feature), 1) AS pct_of_a,
  ROUND(100.0 * SUM(class_bottles = 'C') / SUM(SUM(class_bottles = 'C')) OVER (PARTITION BY feature), 1) AS pct_of_c,
  ROUND(100.0 * SUM(qty) / SUM(SUM(qty)) OVER (PARTITION BY feature), 1)                                 AS pct_bottles
FROM long
GROUP BY feature, value
ORDER BY feature, pct_bottles DESC;
