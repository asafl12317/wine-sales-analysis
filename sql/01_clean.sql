-- 01_clean.sql : clean view used by every analysis query
-- Rules (agreed with the business owner):
--   * returns/credits (qty <= 0) and zero-price rows are removed
--   * vermouth is out of scope (not wine)
--   * "Brand A Line 2" is the same brand as "Brand A" and is merged
DROP VIEW IF EXISTS sales_clean;

CREATE VIEW sales_clean AS
SELECT
  CASE WHEN family = 'Brand A Line 2' THEN 'Brand A'
       ELSE family END          AS brand,
  product,
  qty,
  avg_price,
  qty * avg_price               AS revenue
FROM sales_raw
WHERE qty > 0
  AND avg_price > 0
  AND family NOT IN ('Vermouth X', 'Vermouth Y');
