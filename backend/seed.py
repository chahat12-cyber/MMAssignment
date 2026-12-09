import csv
import os
import psycopg2

url = os.getenv("DATABASE_URL_DIRECT") or os.getenv("DATABASE_URL", "postgresql://sales:sales@db:5432/sales")
if url.startswith("postgresql+asyncpg"):
    url = url.replace("postgresql+asyncpg", "postgresql", 1)
conn = psycopg2.connect(url)
cur = conn.cursor()
base = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(base, "data")

for table, columns, file_name in [
    ("dim_product", ["product_id","product_name","category","brand"], "dim_product.csv"),
    ("dim_store", ["store_id","store_name","region","city"], "dim_store.csv"),
]:
    cur.execute(f"TRUNCATE {table} CASCADE")
    with open(os.path.join(data_dir, file_name), newline="", encoding="utf-8") as fh:
        cur.copy_expert(f"COPY {table} ({','.join(columns)}) FROM STDIN WITH CSV HEADER", fh)

cur.execute("TRUNCATE fact_sales RESTART IDENTITY")
with open(os.path.join(data_dir, "fact_sales.csv"), newline="", encoding="utf-8") as fh:
    cur.copy_expert("COPY fact_sales (sale_id,sale_date,product_id,store_id,quantity,net_amount) FROM STDIN WITH CSV HEADER", fh)
cur.execute("""
    SELECT setval(
        pg_get_serial_sequence('fact_sales', 'sale_id'),
        COALESCE((SELECT MAX(sale_id) FROM fact_sales), 1),
        EXISTS (SELECT 1 FROM fact_sales)
    )
""")
conn.commit()
cur.close()
conn.close()
print("Seed complete")
