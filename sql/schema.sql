PRAGMA foreign_keys = ON;

-- 1. Dimension: Customers
CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id   TEXT PRIMARY KEY,
    age           INTEGER NOT NULL CHECK (age BETWEEN 18 AND 100),
    city          TEXT NOT NULL,
    loyalty_tier  TEXT NOT NULL CHECK (loyalty_tier IN ('Regular', 'Silver', 'Gold'))
);

-- 2. Dimension: Products
CREATE TABLE IF NOT EXISTS dim_products (
    product_id     TEXT PRIMARY KEY,
    product_name   TEXT NOT NULL,
    category       TEXT NOT NULL,
    unit_price_inr REAL NOT NULL CHECK (unit_price_inr > 0)
);

-- 3. Dimension: Date
CREATE TABLE IF NOT EXISTS dim_date (
    date_key     TEXT PRIMARY KEY, -- Format: YYYY-MM-DD
    year         INTEGER NOT NULL,
    quarter      INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month        INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name   TEXT NOT NULL,
    day_of_week  TEXT NOT NULL,
    is_weekend   INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

-- 4. Fact Table: Basket Line Items (exploded from pipe-delimited transactions.csv)
CREATE TABLE IF NOT EXISTS fact_basket_items (
    basket_item_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id   TEXT NOT NULL,
    customer_id      TEXT NOT NULL,
    product_id       TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    payment_method   TEXT NOT NULL CHECK (payment_method IN ('UPI', 'Card', 'Cash')),
    quantity         INTEGER NOT NULL CHECK (quantity > 0),
    line_total_inr   REAL NOT NULL CHECK (line_total_inr > 0),

    FOREIGN KEY (customer_id)      REFERENCES dim_customers(customer_id),
    FOREIGN KEY (product_id)       REFERENCES dim_products(product_id),
    FOREIGN KEY (transaction_date) REFERENCES dim_date(date_key),
    UNIQUE (transaction_id, product_id)
);