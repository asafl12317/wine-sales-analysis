-- 09_abc_bottles_vs_revenue.sql : products that change class when we rank by revenue
SELECT
  class_bottles,
  class_revenue,
  COUNT(*)                                                          AS products,
  CASE WHEN class_revenue < class_bottles THEN 'up'
       WHEN class_revenue > class_bottles THEN 'down'
       ELSE 'same' END                                              AS move
FROM product_class
GROUP BY class_bottles, class_revenue
ORDER BY class_bottles, class_revenue;
