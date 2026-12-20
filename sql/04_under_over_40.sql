-- 04_under_over_40.sql : the headline split - under 40 ILS vs 40 ILS and up
SELECT
  CASE WHEN avg_price < 40 THEN '1. Under 40'
       ELSE '2. 40 and up' END                                    AS price_group,
  SUM(qty)                                                        AS bottles,
  ROUND(SUM(qty) * 100.0 / (SELECT SUM(qty) FROM sales_clean), 1) AS pct_bottles,
  ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM sales_clean), 1) AS pct_revenue,
  ROUND(SUM(revenue) / SUM(qty), 1)                               AS avg_price
FROM sales_clean
GROUP BY price_group
ORDER BY price_group;
