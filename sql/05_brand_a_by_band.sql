-- 05_brand_a_by_band.sql : how much of each price band is the leading brand (Brand A)
SELECT
  CASE WHEN avg_price < 20 THEN '1. Under 20'
       WHEN avg_price < 30 THEN '2. 20-30'
       WHEN avg_price < 40 THEN '3. 30-40'
       WHEN avg_price < 50 THEN '4. 40-50'
       WHEN avg_price < 60 THEN '5. 50-60'
       ELSE '6. 60+' END                                          AS price_band,
  SUM(CASE WHEN brand = 'Brand A' THEN qty ELSE 0 END)            AS brand_a_bottles,
  ROUND(SUM(CASE WHEN brand = 'Brand A' THEN qty ELSE 0 END) * 100.0 / SUM(qty), 1) AS brand_a_share_pct,
  COUNT(DISTINCT CASE WHEN brand = 'Brand A' THEN product END)    AS brand_a_products
FROM sales_clean
GROUP BY price_band
ORDER BY price_band;
