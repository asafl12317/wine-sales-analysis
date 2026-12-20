-- 02_price_bands.sql : bottles and revenue by price band (ILS, net average price)
SELECT
  CASE WHEN avg_price < 20 THEN '1. Under 20'
       WHEN avg_price < 30 THEN '2. 20-30'
       WHEN avg_price < 40 THEN '3. 30-40'
       WHEN avg_price < 50 THEN '4. 40-50'
       WHEN avg_price < 60 THEN '5. 50-60'
       ELSE '6. 60+' END                                          AS price_band,
  SUM(qty)                                                        AS bottles,
  ROUND(SUM(qty) * 100.0 / (SELECT SUM(qty) FROM sales_clean), 1) AS pct_bottles,
  ROUND(SUM(revenue))                                             AS revenue,
  ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM sales_clean), 1) AS pct_revenue,
  COUNT(DISTINCT product)                                         AS products
FROM sales_clean
GROUP BY price_band
ORDER BY price_band;
