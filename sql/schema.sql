-- ====================================================================
-- SCHEMA: Supply Chain & Inventory Optimization
-- Company: Meridian Retail Group (SIMULATED — Educational Use Only)
-- Database: SQLite (portable, no server required)
-- ====================================================================

-- ────────────────────────────────────────────────────────────────────
-- CREATE TABLES
-- ────────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id         TEXT PRIMARY KEY,      -- e.g. SUP001
    supplier_name       TEXT NOT NULL,
    region              TEXT,
    avg_lead_time_days  REAL,                  -- historical average
    lead_time_std_days  REAL,                  -- variability
    on_time_rate        REAL,                  -- 0.0 to 1.0
    contact_email       TEXT
);

CREATE TABLE IF NOT EXISTS products (
    sku_id              TEXT PRIMARY KEY,      -- e.g. SKU001
    product_name        TEXT NOT NULL,
    category            TEXT,
    supplier_id         TEXT REFERENCES suppliers(supplier_id),
    unit_cost           REAL,                  -- cost to purchase
    unit_price          REAL,                  -- selling price
    reorder_quantity    INTEGER,               -- standard order qty
    abc_manual_label    TEXT                   -- A/B/C (reference only)
);

CREATE TABLE IF NOT EXISTS locations (
    location_id         TEXT PRIMARY KEY,      -- e.g. LOC001
    location_name       TEXT NOT NULL,
    region              TEXT,
    capacity_units      INTEGER
);

CREATE TABLE IF NOT EXISTS date_dim (
    date                TEXT PRIMARY KEY,
    year                INTEGER,
    quarter             INTEGER,
    month               INTEGER,
    month_name          TEXT,
    week                INTEGER,
    day_of_week         INTEGER,
    day_name            TEXT,
    is_weekend          INTEGER                -- 0 or 1
);

CREATE TABLE IF NOT EXISTS sales (
    sale_id             TEXT PRIMARY KEY,      -- e.g. SL000001
    date                TEXT REFERENCES date_dim(date),
    sku_id              TEXT REFERENCES products(sku_id),
    location_id         TEXT REFERENCES locations(location_id),
    units_sold          INTEGER,
    unit_price          REAL,
    revenue             REAL,
    cogs                REAL                   -- cost of goods sold
);

CREATE TABLE IF NOT EXISTS inventory (
    inventory_id        TEXT PRIMARY KEY,      -- e.g. INV000001
    snapshot_date       TEXT,                  -- monthly snapshot
    sku_id              TEXT REFERENCES products(sku_id),
    location_id         TEXT REFERENCES locations(location_id),
    units_on_hand       INTEGER,               -- 0 = stockout
    inventory_value     REAL                   -- units_on_hand * unit_cost
);

CREATE TABLE IF NOT EXISTS purchase_orders (
    po_id               TEXT PRIMARY KEY,      -- e.g. PO00001
    order_date          TEXT,
    expected_delivery_date TEXT,
    actual_delivery_date   TEXT,
    sku_id              TEXT REFERENCES products(sku_id),
    supplier_id         TEXT REFERENCES suppliers(supplier_id),
    location_id         TEXT REFERENCES locations(location_id),
    quantity_ordered    INTEGER,
    unit_cost           REAL,
    total_cost          REAL,
    is_on_time          INTEGER,               -- 1 = on time, 0 = late
    lead_time_days      INTEGER,               -- actual total lead time
    delay_days          INTEGER                -- days late (0 if on time)
);

-- ────────────────────────────────────────────────────────────────────
-- IMPORT DATA (SQLite CLI)
-- ────────────────────────────────────────────────────────────────────
-- Run these in the SQLite CLI after opening the database:
--
-- .mode csv
-- .import ../data/suppliers.csv suppliers
-- .import ../data/products.csv products
-- .import ../data/locations.csv locations
-- .import ../data/date_dim.csv date_dim
-- .import ../data/sales.csv sales
-- .import ../data/inventory.csv inventory
-- .import ../data/purchase_orders.csv purchase_orders
-- ────────────────────────────────────────────────────────────────────

-- ────────────────────────────────────────────────────────────────────
-- VERIFY IMPORTS
-- ────────────────────────────────────────────────────────────────────
-- SELECT 'suppliers'       AS tbl, COUNT(*) AS rows FROM suppliers
-- UNION ALL
-- SELECT 'products',        COUNT(*) FROM products
-- UNION ALL
-- SELECT 'locations',       COUNT(*) FROM locations
-- UNION ALL
-- SELECT 'sales',           COUNT(*) FROM sales
-- UNION ALL
-- SELECT 'inventory',       COUNT(*) FROM inventory
-- UNION ALL
-- SELECT 'purchase_orders', COUNT(*) FROM purchase_orders;
