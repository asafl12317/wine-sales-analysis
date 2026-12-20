-- 03_brands.sql : top 7 brands by bottles, the rest grouped as "Others"
WITH brand_totals AS (
  SELECT brand, SUM(qty) AS bottles, SUM(revenue) AS revenue
  FROM sales_clean
  GROUP BY brand
),
ranked AS (
  SELECT brand, bottles, revenue,
         ROW_NUMBER() OVER (ORDER BY bottles DESC) AS rn,
         SUM(bottles) OVER ()                      AS total_bottles,
         SUM(revenue) OVER ()                      AS total_revenue
  FROM brand_totals
)
SELECT
  CASE WHEN rn <= 7 THEN brand ELSE 'Others' END      AS brand_group,
  SUM(bottles)                                        AS bottles,
  ROUND(SUM(bottles) * 100.0 / MAX(total_bottles), 1) AS pct_bottles,
  ROUND(SUM(revenue) * 100.0 / MAX(total_revenue), 1) AS pct_revenue
FROM ranked
GROUP BY brand_group
ORDER BY MIN(rn);
