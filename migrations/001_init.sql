CREATE TABLE IF NOT EXISTS dim_product (
  product_id INT PRIMARY KEY,
  product_name TEXT NOT NULL,
  category TEXT NOT NULL,
  brand TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dim_store (
  store_id INT PRIMARY KEY,
  store_name TEXT NOT NULL,
  region TEXT NOT NULL,
  city TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_sales (
  sale_id BIGSERIAL PRIMARY KEY,
  sale_date DATE NOT NULL,
  product_id INT NOT NULL REFERENCES dim_product(product_id),
  store_id INT NOT NULL REFERENCES dim_store(store_id),
  quantity INT NOT NULL CHECK (quantity > 0),
  net_amount NUMERIC(12,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_fact_sales_date ON fact_sales(sale_date);
CREATE INDEX IF NOT EXISTS idx_fact_sales_store ON fact_sales(store_id);
