CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    unit_cost NUMERIC(12,4),
    unit_price NUMERIC(12,4),
    lead_time_days INT DEFAULT 7,
    safety_stock INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE sales_data (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    sale_date DATE NOT NULL,
    quantity INT NOT NULL,
    store_id VARCHAR(50),
    price NUMERIC(12,4),
    is_promo BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_sales_data_product_date ON sales_data(product_id, sale_date);
CREATE INDEX idx_sales_data_store ON sales_data(store_id);

CREATE TABLE inventory (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    store_id VARCHAR(50),
    quantity_on_hand INT NOT NULL DEFAULT 0,
    quantity_committed INT NOT NULL DEFAULT 0,
    recorded_at DATE NOT NULL DEFAULT CURRENT_DATE,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_inventory_product_store ON inventory(product_id, store_id);

CREATE TABLE forecast_results (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    forecast_date DATE NOT NULL,
    predicted_quantity NUMERIC(12,4) NOT NULL,
    lower_bound NUMERIC(12,4),
    upper_bound NUMERIC(12,4),
    model_version VARCHAR(50),
    generated_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_forecast_results_product_date ON forecast_results(product_id, forecast_date);

CREATE TABLE stock_risk (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    risk_level VARCHAR(20) NOT NULL CHECK (risk_level IN ('low','medium','high','critical')),
    suggested_reorder_qty INT,
    days_until_stockout INT,
    calculated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE production_plans (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    week_start DATE NOT NULL,
    planned_quantity INT NOT NULL,
    priority INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending','approved','in_progress','completed')),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE distribution_plans (
    id BIGSERIAL PRIMARY KEY,
    product_id UUID NOT NULL REFERENCES products(id),
    store_id VARCHAR(50) NOT NULL,
    week_start DATE NOT NULL,
    allocated_quantity INT NOT NULL,
    priority INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending','shipped','delivered')),
    created_at TIMESTAMPTZ DEFAULT now()
);
