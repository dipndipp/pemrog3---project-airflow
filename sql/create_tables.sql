-- DDL for Online Retail Clean Table
-- Reference: docs/preprocessing/output_schema.md

CREATE TABLE IF NOT EXISTS online_retail_clean (
    id SERIAL PRIMARY KEY,
    invoice_no TEXT NOT NULL,
    stock_code TEXT NOT NULL,
    description TEXT,
    quantity BIGINT NOT NULL,
    invoice_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    unit_price DOUBLE PRECISION NOT NULL,
    customer_id TEXT,
    country TEXT NOT NULL,
    total_amount DOUBLE PRECISION NOT NULL,
    is_cancelled BOOLEAN NOT NULL,
    is_return BOOLEAN NOT NULL,
    loaded_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_retail_invoice_no ON online_retail_clean (invoice_no);
CREATE INDEX IF NOT EXISTS idx_retail_customer_id ON online_retail_clean (customer_id);
CREATE INDEX IF NOT EXISTS idx_retail_invoice_date ON online_retail_clean (invoice_date);
