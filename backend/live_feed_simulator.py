"""Run outside Docker or as a container to insert a random sale periodically."""
import argparse
import datetime as dt
import os
import random
import time
import psycopg2

parser = argparse.ArgumentParser()
parser.add_argument("--interval", type=float, default=3.0)
args = parser.parse_args()
url = os.getenv("DATABASE_URL_DIRECT") or os.getenv("DATABASE_URL", "postgresql://sales:sales@localhost:5432/sales")
if url.startswith("postgresql+asyncpg"):
    url = url.replace("postgresql+asyncpg", "postgresql", 1)
conn = psycopg2.connect(url)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT product_id FROM dim_product")
products = [row[0] for row in cur.fetchall()]
cur.execute("SELECT store_id FROM dim_store")
stores = [row[0] for row in cur.fetchall()]
print(f"Streaming sales every {args.interval}s")
while True:
    quantity = random.choice([1, 1, 2, 3])
    amount = round(random.choice([199, 499, 799, 1299, 2999]) * quantity * random.choice([1, 1, 0.9]), 2)
    cur.execute(
        "INSERT INTO fact_sales(sale_date, product_id, store_id, quantity, net_amount) VALUES (%s,%s,%s,%s,%s)",
        (dt.date.today(), random.choice(products), random.choice(stores), quantity, amount),
    )
    time.sleep(args.interval)
