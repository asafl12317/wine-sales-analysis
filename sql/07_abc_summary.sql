-- 07_abc_summary.sql : how much each class brings
SELECT
  class_bottles                                                   AS class,
  COUNT(*)                                                        AS products,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)              AS pct_products,
  ROUND(100.0 * SUM(qty) / SUM(SUM(qty)) OVER (), 1)              AS pct_bottles,
  ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)      AS pct_revenue
FROM product_class
GROUP BY class_bottles
ORDER BY class_bottles;
