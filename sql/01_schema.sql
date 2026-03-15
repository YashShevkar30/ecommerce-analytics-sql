-- E-Commerce Data Warehouse Schema
-- Designed for analytics: star schema with fact and dimension tables

CREATE TABLE dim_customers (
    customer_id SERIAL PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE,
    segment VARCHAR(30) CHECK (segment IN ('Consumer', 'Corporate', 'Enterprise')),
    region VARCHAR(50),
    city VARCHAR(80),
    signup_date DATE NOT NULL,
    lifetime_value NUMERIC(12, 2) DEFAULT 0,
    is_churned BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dim_products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    category VARCHAR(80),
    sub_category VARCHAR(80),
    brand VARCHAR(100),
    unit_cost NUMERIC(10, 2),
    unit_price NUMERIC(10, 2),
    margin_pct NUMERIC(5, 2) GENERATED ALWAYS AS (
        CASE WHEN unit_price > 0 THEN ((unit_price - unit_cost) / unit_price * 100) ELSE 0 END
    ) STORED
);

CREATE TABLE dim_time (
    date_id DATE PRIMARY KEY,
    day_of_week INT,
    day_name VARCHAR(10),
    week_number INT,
    month_number INT,
    month_name VARCHAR(10),
    quarter INT,
    year INT,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN DEFAULT FALSE
);

CREATE TABLE fact_orders (
    order_id VARCHAR(20) PRIMARY KEY,
    customer_id INT REFERENCES dim_customers(customer_id),
    order_date DATE REFERENCES dim_time(date_id),
    ship_date DATE,
    ship_mode VARCHAR(30),
    status VARCHAR(20) DEFAULT 'completed',
    total_amount NUMERIC(12, 2),
    discount_amount NUMERIC(10, 2) DEFAULT 0,
    shipping_cost NUMERIC(10, 2) DEFAULT 0,
    profit NUMERIC(12, 2)
);

CREATE TABLE fact_order_items (
    item_id SERIAL PRIMARY KEY,
    order_id VARCHAR(20) REFERENCES fact_orders(order_id),
    product_id INT REFERENCES dim_products(product_id),
    quantity INT NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2),
    discount_pct NUMERIC(5, 2) DEFAULT 0,
    line_total NUMERIC(12, 2),
    profit NUMERIC(10, 2)
);

-- Indexes for query performance
CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_orders_date ON fact_orders(order_date);
CREATE INDEX idx_items_order ON fact_order_items(order_id);
CREATE INDEX idx_items_product ON fact_order_items(product_id);
CREATE INDEX idx_customers_segment ON dim_customers(segment);
