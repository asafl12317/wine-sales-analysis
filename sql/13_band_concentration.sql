-- 13_band_concentration.sql : is a price band strong, or only a few products in it?
WITH ranked AS (
  SELECT
    p.price_band, p.qty, f.color,
    ROW_NUMBER() OVER (PARTITION BY p.price_band ORDER BY p.qty DESC, p.product) AS rn
  FROM product_class p
  JOIN product_features f ON f.product = p.product
)
SELECT
  price_band,
  COUNT(*)                                                                    AS products,
  ROUND(100.0 * SUM(CASE WHEN rn <= 3 THEN qty ELSE 0 END) / SUM(qty), 1)     AS pct_from_top_3,
  ROUND(100.0 * SUM(qty) / SUM(SUM(qty)) OVER (), 1)                          AS pct_of_all_bottles,
  ROUND(100.0 * SUM(CASE WHEN rn > 3 THEN qty ELSE 0 END)
        / SUM(SUM(qty)) OVER (), 1)                                           AS pct_of_all_without_top_3,
  ROUND(100.0 * SUM(CASE WHEN color = 'white' THEN qty ELSE 0 END) / SUM(qty), 1) AS pct_white,
  ROUND(100.0 * SUM(CASE WHEN color = 'red' THEN qty ELSE 0 END) / SUM(qty), 1)   AS pct_red
FROM ranked
GROUP BY price_band
ORDER BY price_band;
