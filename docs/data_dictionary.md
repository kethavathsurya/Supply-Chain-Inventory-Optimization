# Data Dictionary
## Supply Chain & Inventory Optimization — Meridian Retail Group (Simulated)

---

## Table: suppliers

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| supplier_id | TEXT | Unique supplier identifier | SUP001 |
| supplier_name | TEXT | Supplier company name | Apex Logistics Co. |
| region | TEXT | Geographic region | North |
| avg_lead_time_days | REAL | Historical average days from PO to delivery | 7.0 |
| lead_time_std_days | REAL | Standard deviation of lead times (variability) | 1.0 |
| on_time_rate | REAL | Fraction of orders delivered on or before expected date (0–1) | 0.95 |
| contact_email | TEXT | Contact email (illustrative) | orders@apexlogistics.com |

---

## Table: products

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| sku_id | TEXT | Stock Keeping Unit identifier | SKU001 |
| product_name | TEXT | Full product description | Bluetooth Headphones Pro |
| category | TEXT | Product category | Audio |
| supplier_id | TEXT | FK → suppliers.supplier_id | SUP001 |
| unit_cost | REAL | Cost per unit (purchase price) | 45.00 |
| unit_price | REAL | Selling price per unit | 89.99 |
| reorder_quantity | INTEGER | Standard order quantity | 200 |
| abc_manual_label | TEXT | Reference ABC classification | A |

---

## Table: locations

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| location_id | TEXT | Unique location identifier | LOC001 |
| location_name | TEXT | Warehouse / distribution center name | Chicago Warehouse |
| region | TEXT | Geographic region | Midwest |
| capacity_units | INTEGER | Maximum storage capacity in units | 50000 |

---

## Table: date_dim

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| date | TEXT | Calendar date (YYYY-MM-DD) | 2023-01-01 |
| year | INTEGER | Calendar year | 2023 |
| quarter | INTEGER | Quarter (1–4) | 1 |
| month | INTEGER | Month number (1–12) | 1 |
| month_name | TEXT | Full month name | January |
| week | INTEGER | ISO week number | 1 |
| day_of_week | INTEGER | Day of week (0=Monday) | 6 |
| day_name | TEXT | Day name | Sunday |
| is_weekend | INTEGER | 1 if weekend, 0 if weekday | 1 |

---

## Table: sales

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| sale_id | TEXT | Unique transaction identifier | SL000001 |
| date | TEXT | Transaction date | 2023-01-03 |
| sku_id | TEXT | FK → products.sku_id | SKU001 |
| location_id | TEXT | FK → locations.location_id | LOC001 |
| units_sold | INTEGER | Quantity sold in this transaction | 14 |
| unit_price | REAL | Selling price per unit at time of sale | 89.99 |
| revenue | REAL | Total revenue = units_sold × unit_price | 1259.86 |
| cogs | REAL | Cost of goods sold = units_sold × unit_cost | 630.00 |

**Notes:**
- Sales records represent aggregated daily transactions per SKU per location
- Demand spikes (occasional 2-3x normal volume) are present in ~5% of records
- Revenue and COGS calculated at transaction level

---

## Table: inventory

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| inventory_id | TEXT | Unique snapshot identifier | INV000001 |
| snapshot_date | TEXT | First day of the month (monthly snapshot) | 2023-01-01 |
| sku_id | TEXT | FK → products.sku_id | SKU001 |
| location_id | TEXT | FK → locations.location_id | LOC001 |
| units_on_hand | INTEGER | Units in stock at snapshot date. 0 = stockout. | 185 |
| inventory_value | REAL | units_on_hand × unit_cost | 8325.00 |

**Notes:**
- Snapshots taken at the beginning of each month
- units_on_hand = 0 represents a stockout event
- inventory_value uses the current unit_cost at time of data generation
- 24 months × 20 SKUs × 4 locations = 1,920 total records

---

## Table: purchase_orders

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| po_id | TEXT | Unique purchase order identifier | PO00001 |
| order_date | TEXT | Date order was placed | 2023-01-04 |
| expected_delivery_date | TEXT | Planned delivery date (based on avg lead time) | 2023-01-11 |
| actual_delivery_date | TEXT | Actual delivery date (may differ due to delays) | 2023-01-14 |
| sku_id | TEXT | FK → products.sku_id | SKU001 |
| supplier_id | TEXT | FK → suppliers.supplier_id | SUP001 |
| location_id | TEXT | FK → locations.location_id | LOC001 |
| quantity_ordered | INTEGER | Units ordered | 202 |
| unit_cost | REAL | Cost per unit at time of ordering (slight variation) | 45.32 |
| total_cost | REAL | quantity_ordered × unit_cost | 9154.64 |
| is_on_time | INTEGER | 1 if actual ≤ expected delivery, 0 if late | 0 |
| lead_time_days | INTEGER | Actual days from order to delivery | 10 |
| delay_days | INTEGER | Days beyond expected (0 if on time) | 3 |

**Notes:**
- ~18–24 purchase orders generated per SKU over the 2-year period
- DeltaSource International (SUP004) has the highest delay_days and lowest is_on_time rate
- Unit cost includes ±3% random variation from product baseline

---

## Key Relationships

```
products.supplier_id    → suppliers.supplier_id
products.sku_id         → sales.sku_id
products.sku_id         → inventory.sku_id
products.sku_id         → purchase_orders.sku_id
suppliers.supplier_id   → purchase_orders.supplier_id
locations.location_id   → sales.location_id
locations.location_id   → inventory.location_id
locations.location_id   → purchase_orders.location_id
date_dim.date           → sales.date
```

---

## Assumptions & Limitations

1. **Synthetic data**: All records are computer-generated. Patterns are designed to simulate realistic inventory problems but do not represent real transactions.
2. **Monthly inventory snapshots**: Real companies often track inventory daily or in real-time. Monthly snapshots simplify the model and are typical for student-accessible datasets.
3. **Uniform lead time per supplier**: In reality, lead times vary by product, order size, and season. This model uses supplier-level averages.
4. **No returns or adjustments**: Sales returns, write-offs, and inventory adjustments are not modeled.
5. **No unit-cost inflation**: Prices are held constant. Real analysis would need inflation adjustment for multi-year comparisons.
6. **Demand stationarity**: Base demand is stationary with seasonal factors applied. Real demand may trend upward or downward over time.
7. **No location-specific reorder policies**: Reorder points calculated at the SKU level (aggregated across locations) for simplicity.
