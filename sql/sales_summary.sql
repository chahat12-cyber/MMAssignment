-- MTD uses the first through report date.
-- LMTD starts on the first day of the previous month and ends after the same
-- elapsed number of days. If the report date is day 31 and the previous month
-- has only 30 days, the end is clamped by "least" to the prior month end.
WITH params AS (
  SELECT CAST(:report_date AS DATE) AS report_date,
         CAST(:report_date AS DATE) - (EXTRACT(DAY FROM CAST(:report_date AS DATE))::int - 1) AS mtd_start,
         (CAST(:report_date AS DATE) - (EXTRACT(DAY FROM CAST(:report_date AS DATE))::int - 1)) - INTERVAL '1 month' AS lm_start
),
bounds AS (
  SELECT report_date, mtd_start, lm_start,
         LEAST(
           lm_start + CAST(GREATEST(1, EXTRACT(DAY FROM report_date)::int) AS INTEGER) * INTERVAL '1 day' - INTERVAL '1 day',
           (lm_start + INTERVAL '1 month') - INTERVAL '1 day'
         ) AS lm_end
  FROM params
),
category_sales AS (
  SELECT p.category,
         SUM(CASE WHEN f.sale_date BETWEEN b.mtd_start AND b.report_date THEN f.net_amount ELSE 0 END) AS mtd_amount,
         SUM(CASE WHEN f.sale_date BETWEEN b.mtd_start AND b.report_date THEN f.quantity ELSE 0 END) AS mtd_quantity,
         SUM(CASE WHEN f.sale_date BETWEEN b.lm_start AND b.lm_end THEN f.net_amount ELSE 0 END) AS lmtd_amount
  FROM fact_sales f
  JOIN dim_product p ON p.product_id = f.product_id
  JOIN dim_store s ON s.store_id = f.store_id
  CROSS JOIN bounds b
  WHERE (:region IS NULL OR s.region = :region)
  GROUP BY p.category
),
categories AS (
  SELECT DISTINCT category
  FROM dim_product
),
result AS (
  SELECT c.category,
         COALESCE(s.mtd_amount, 0) AS mtd_amount,
         COALESCE(s.mtd_quantity, 0) AS mtd_quantity,
         COALESCE(s.lmtd_amount, 0) AS lmtd_amount
  FROM categories c
  LEFT JOIN category_sales s ON s.category = c.category
)
SELECT r.category, r.mtd_amount, r.mtd_quantity, r.lmtd_amount,
       r.mtd_amount - r.lmtd_amount AS absolute_change,
       CASE WHEN r.lmtd_amount = 0 THEN NULL
            ELSE ROUND((r.mtd_amount - r.lmtd_amount) * 100.0 / r.lmtd_amount, 2)
       END AS percentage_change,
       CASE WHEN SUM(r.mtd_amount) OVER () = 0 THEN 0
            ELSE ROUND(r.mtd_amount * 100.0 / SUM(r.mtd_amount) OVER (), 2)
       END AS mtd_share
FROM result r
ORDER BY r.mtd_amount DESC, r.category;
