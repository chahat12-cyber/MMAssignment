SUMMARY_SQL = """
WITH params AS (
  SELECT CAST(:report_date AS DATE) AS report_date,
         CAST(:mtd_start AS DATE) AS mtd_start,
         CAST(:lmtd_start AS DATE) AS lmtd_start,
         CAST(:lmtd_end AS DATE) AS lmtd_end
),
category_sales AS (
  SELECT p.category,
         SUM(CASE WHEN f.sale_date BETWEEN pms.mtd_start AND pms.report_date THEN f.net_amount ELSE 0 END) AS mtd_amount,
         SUM(CASE WHEN f.sale_date BETWEEN pms.mtd_start AND pms.report_date THEN f.quantity ELSE 0 END) AS mtd_quantity,
         SUM(CASE WHEN f.sale_date BETWEEN pms.lmtd_start AND pms.lmtd_end THEN f.net_amount ELSE 0 END) AS lmtd_amount
  FROM fact_sales f
  JOIN dim_product p ON p.product_id = f.product_id
  JOIN dim_store s ON s.store_id = f.store_id
  CROSS JOIN params pms
  WHERE (CAST(:region AS TEXT) IS NULL OR s.region = CAST(:region AS TEXT))
  GROUP BY p.category
),
categories AS (
  SELECT DISTINCT category
  FROM dim_product
),
result AS (
  SELECT c.category,
         COALESCE(cs.mtd_amount, 0) AS mtd_amount,
         COALESCE(cs.mtd_quantity, 0) AS mtd_quantity,
         COALESCE(cs.lmtd_amount, 0) AS lmtd_amount
  FROM categories c
  LEFT JOIN category_sales cs ON cs.category = c.category
)
SELECT category, mtd_amount, mtd_quantity, lmtd_amount,
       mtd_amount - COALESCE(lmtd_amount, 0) AS absolute_change,
       CASE WHEN COALESCE(lmtd_amount, 0) = 0 THEN NULL
            ELSE ROUND((mtd_amount - lmtd_amount) * 100.0 / lmtd_amount, 2) END AS percentage_change,
       CASE WHEN SUM(mtd_amount) OVER () = 0 THEN 0
            ELSE ROUND(mtd_amount * 100.0 / SUM(mtd_amount) OVER (), 2) END AS mtd_share
FROM result
ORDER BY mtd_amount DESC, category
"""

LIVE_EVENTS_SQL = """
SELECT f.sale_id, f.sale_date, f.quantity, f.net_amount,
       p.category, s.region, s.store_name
FROM fact_sales f
JOIN dim_product p ON p.product_id = f.product_id
JOIN dim_store s ON s.store_id = f.store_id
WHERE f.sale_id > :last_seen
  AND (CAST(:region AS TEXT) IS NULL OR s.region = CAST(:region AS TEXT))
ORDER BY f.sale_id
LIMIT 100
"""
