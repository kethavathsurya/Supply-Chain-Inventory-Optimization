"""
Supply Chain & Inventory Optimization — Synthetic Data Generator
================================================================
This script generates realistic simulated data for a fictional retail company
called "Meridian Retail Group". All data is synthetic and does not represent
any real company.

Data is designed to reflect realistic inventory problems:
- Some SKUs experience frequent stockouts
- Some SKUs are chronically overstocked
- Some suppliers have long/unreliable lead times
- Demand varies by season and SKU
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

np.random.seed(42)
random.seed(42)

# ─────────────────────────────────────────────
# OUTPUT DIRECTORY
# ─────────────────────────────────────────────
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────────────────────────
# 1. DIMENSION: SUPPLIERS
# ─────────────────────────────────────────────
suppliers = pd.DataFrame({
    "supplier_id": ["SUP001", "SUP002", "SUP003", "SUP004", "SUP005"],
    "supplier_name": [
        "Apex Logistics Co.",
        "BlueLine Distributors",
        "Coastal Supply Partners",
        "DeltaSource International",
        "Eastfield Wholesale"
    ],
    "region": ["North", "South", "West", "East", "Central"],
    "avg_lead_time_days": [7, 14, 10, 21, 5],
    "lead_time_std_days": [1, 5, 2, 7, 1],    # variability
    "on_time_rate": [0.95, 0.72, 0.88, 0.61, 0.97],  # reliability
    "contact_email": [
        "orders@apexlogistics.com",
        "supply@bluelinedist.com",
        "info@coastalsupply.com",
        "procurement@deltasource.com",
        "orders@eastfieldwholesale.com"
    ]
})

# ─────────────────────────────────────────────
# 2. DIMENSION: PRODUCTS / SKUs
# ─────────────────────────────────────────────
products = pd.DataFrame({
    "sku_id": [
        "SKU001", "SKU002", "SKU003", "SKU004", "SKU005",
        "SKU006", "SKU007", "SKU008", "SKU009", "SKU010",
        "SKU011", "SKU012", "SKU013", "SKU014", "SKU015",
        "SKU016", "SKU017", "SKU018", "SKU019", "SKU020"
    ],
    "product_name": [
        "Bluetooth Headphones Pro",
        "USB-C Charging Hub",
        "Wireless Keyboard Elite",
        "Ergonomic Mouse",
        "Monitor Stand Adjustable",
        "Laptop Sleeve 15-inch",
        "HDMI Cable 2m",
        "Webcam HD 1080p",
        "External SSD 1TB",
        "Desk Lamp LED",
        "Portable Power Bank",
        "Screen Cleaning Kit",
        "Cable Management Box",
        "Mechanical Keyboard",
        "Gaming Headset",
        "Smart Surge Protector",
        "Desk Organizer Set",
        "Laptop Stand Aluminum",
        "Wireless Mouse Compact",
        "Type-C to HDMI Adapter"
    ],
    "category": [
        "Audio", "Accessories", "Input Devices", "Input Devices", "Furniture",
        "Accessories", "Cables", "Video", "Storage", "Lighting",
        "Power", "Accessories", "Accessories", "Input Devices", "Audio",
        "Power", "Furniture", "Furniture", "Input Devices", "Cables"
    ],
    "supplier_id": [
        "SUP001", "SUP002", "SUP003", "SUP001", "SUP004",
        "SUP005", "SUP005", "SUP003", "SUP002", "SUP004",
        "SUP001", "SUP005", "SUP005", "SUP002", "SUP001",
        "SUP003", "SUP004", "SUP003", "SUP005", "SUP002"
    ],
    "unit_cost": [
        45.00, 22.50, 38.00, 15.00, 28.00,
        12.00, 4.50, 55.00, 80.00, 18.00,
        25.00, 6.00, 14.00, 70.00, 52.00,
        32.00, 16.00, 35.00, 18.00, 8.50
    ],
    "unit_price": [
        89.99, 44.99, 74.99, 29.99, 54.99,
        24.99, 9.99, 109.99, 159.99, 34.99,
        49.99, 12.99, 27.99, 139.99, 99.99,
        59.99, 29.99, 69.99, 34.99, 17.99
    ],
    "reorder_quantity": [
        200, 300, 150, 400, 100,
        500, 1000, 100, 80, 250,
        300, 800, 400, 75, 150,
        200, 300, 100, 350, 600
    ],
    "abc_manual_label": [
        "A", "A", "A", "B", "B",
        "B", "C", "A", "A", "C",
        "B", "C", "C", "A", "A",
        "B", "C", "B", "B", "C"
    ]
})

# ─────────────────────────────────────────────
# 3. DIMENSION: LOCATIONS
# ─────────────────────────────────────────────
locations = pd.DataFrame({
    "location_id": ["LOC001", "LOC002", "LOC003", "LOC004"],
    "location_name": ["Chicago Warehouse", "Dallas Distribution", "Seattle Hub", "Miami Fulfillment"],
    "region": ["Midwest", "South", "West", "Southeast"],
    "capacity_units": [50000, 40000, 35000, 30000]
})

# ─────────────────────────────────────────────
# 4. DATE DIMENSION
# ─────────────────────────────────────────────
start_date = datetime(2023, 1, 1)
end_date = datetime(2024, 12, 31)
date_range = pd.date_range(start=start_date, end=end_date, freq="D")

date_dim = pd.DataFrame({
    "date": date_range,
    "year": date_range.year,
    "quarter": date_range.quarter,
    "month": date_range.month,
    "month_name": date_range.strftime("%B"),
    "week": date_range.isocalendar().week.astype(int),
    "day_of_week": date_range.dayofweek,
    "day_name": date_range.strftime("%A"),
    "is_weekend": date_range.dayofweek >= 5
})

# ─────────────────────────────────────────────
# 5. FACT: SALES / ORDERS
# ─────────────────────────────────────────────
# Simulate daily sales for each SKU at each location
# with seasonality, demand spikes, and variability

def get_seasonal_factor(month):
    """
    Retail electronics: strong Q4 (Nov-Dec holiday season),
    moderate spring, slow summer.
    """
    factors = {
        1: 0.80, 2: 0.75, 3: 0.85, 4: 0.90, 5: 0.88, 6: 0.82,
        7: 0.78, 8: 0.80, 9: 0.90, 10: 0.95, 11: 1.25, 12: 1.40
    }
    return factors.get(month, 1.0)

# Base daily demand by SKU (units sold per day at 1 location)
base_demand = {
    "SKU001": 12, "SKU002": 18, "SKU003": 10, "SKU004": 22, "SKU005": 6,
    "SKU006": 15, "SKU007": 35, "SKU008": 8,  "SKU009": 5,  "SKU010": 9,
    "SKU011": 14, "SKU012": 25, "SKU013": 12, "SKU014": 4,  "SKU015": 7,
    "SKU016": 10, "SKU017": 8,  "SKU018": 6,  "SKU019": 16, "SKU020": 20
}

# Demand variability coefficient of variation
demand_cv = {
    "SKU001": 0.25, "SKU002": 0.20, "SKU003": 0.30, "SKU004": 0.15, "SKU005": 0.40,
    "SKU006": 0.18, "SKU007": 0.12, "SKU008": 0.35, "SKU009": 0.45, "SKU010": 0.28,
    "SKU011": 0.22, "SKU012": 0.10, "SKU013": 0.15, "SKU014": 0.50, "SKU015": 0.30,
    "SKU016": 0.20, "SKU017": 0.35, "SKU018": 0.40, "SKU019": 0.18, "SKU020": 0.12
}

sales_records = []
sale_id = 1

months_2yr = pd.date_range(start="2023-01-01", end="2024-12-31", freq="MS")

for _, row in date_dim.iterrows():
    date = row["date"]
    month = row["month"]
    sf = get_seasonal_factor(month)

    # Only generate sales on ~85% of days (some days no orders)
    if random.random() < 0.85:
        # Random number of SKUs sold each day
        skus_today = random.sample(list(base_demand.keys()), k=random.randint(8, 20))
        for sku in skus_today:
            location = random.choice(locations["location_id"].tolist())
            base = base_demand[sku]
            cv = demand_cv[sku]
            std = base * cv
            units = max(0, int(np.random.normal(base * sf, std)))

            # Occasional demand spike (5% chance)
            if random.random() < 0.05:
                units = int(units * random.uniform(1.8, 3.0))

            if units > 0:
                revenue = units * products.loc[products["sku_id"] == sku, "unit_price"].values[0]
                cost = units * products.loc[products["sku_id"] == sku, "unit_cost"].values[0]
                sales_records.append({
                    "sale_id": f"SL{sale_id:06d}",
                    "date": date.date(),
                    "sku_id": sku,
                    "location_id": location,
                    "units_sold": units,
                    "unit_price": products.loc[products["sku_id"] == sku, "unit_price"].values[0],
                    "revenue": round(revenue, 2),
                    "cogs": round(cost, 2)
                })
                sale_id += 1

sales = pd.DataFrame(sales_records)
print(f"[OK] Sales records generated: {len(sales):,}")

# ---------------------------------------------
# 6. FACT: INVENTORY SNAPSHOTS (Monthly)
# ---------------------------------------------
# Monthly inventory snapshots at each location
inventory_records = []
inv_id = 1

# Starting inventory levels
starting_inv = {
    "SKU001": 800, "SKU002": 1500, "SKU003": 600, "SKU004": 2000, "SKU005": 900,
    "SKU006": 2500, "SKU007": 5000, "SKU008": 400, "SKU009": 300, "SKU010": 1200,
    "SKU011": 1100, "SKU012": 4000, "SKU013": 1800, "SKU014": 600, "SKU015": 500,
    "SKU016": 1000, "SKU017": 1200, "SKU018": 700, "SKU019": 1400, "SKU020": 2800
}

snapshot_months = pd.date_range(start="2023-01-01", end="2024-12-31", freq="MS")

for month_start in snapshot_months:
    for sku in products["sku_id"].tolist():
        for loc in locations["location_id"].tolist():
            base = starting_inv[sku] // len(locations)
            # Simulate inventory fluctuation
            inv = max(0, int(np.random.normal(base, base * 0.20)))

            # Simulate stockout months for problem SKUs
            if sku in ["SKU001", "SKU008", "SKU009", "SKU014"] and random.random() < 0.25:
                inv = 0  # stockout

            # Simulate overstock for slow-moving SKUs
            if sku in ["SKU005", "SKU010", "SKU017", "SKU013"] and random.random() < 0.60:
                inv = int(base * random.uniform(1.8, 3.5))

            unit_cost = products.loc[products["sku_id"] == sku, "unit_cost"].values[0]
            inventory_records.append({
                "inventory_id": f"INV{inv_id:06d}",
                "snapshot_date": month_start.date(),
                "sku_id": sku,
                "location_id": loc,
                "units_on_hand": inv,
                "inventory_value": round(inv * unit_cost, 2)
            })
            inv_id += 1

inventory = pd.DataFrame(inventory_records)
print(f"[OK] Inventory snapshots generated: {len(inventory):,}")

# ---------------------------------------------
# 7. FACT: PURCHASE ORDERS
# ---------------------------------------------
po_records = []
po_id = 1

for _, product in products.iterrows():
    supplier_id = product["supplier_id"]
    supplier = suppliers[suppliers["supplier_id"] == supplier_id].iloc[0]
    avg_lt = int(supplier["avg_lead_time_days"])
    std_lt = int(supplier["lead_time_std_days"])
    on_time = float(supplier["on_time_rate"])

    # Generate ~18-24 purchase orders per SKU over 2 years
    num_pos = random.randint(18, 24)
    order_date = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 30))

    for i in range(num_pos):
        # Actual lead time (with variability)
        actual_lt = max(1, int(np.random.normal(avg_lt, std_lt)))

        # On-time delivery?
        is_on_time = random.random() < on_time
        if not is_on_time:
            delay = random.randint(3, 14)
            actual_lt += delay

        expected_delivery = order_date + timedelta(days=int(avg_lt))
        actual_delivery = order_date + timedelta(days=int(actual_lt))

        qty = product["reorder_quantity"] + random.randint(-20, 20)
        qty = max(10, qty)
        unit_cost = product["unit_cost"] * random.uniform(0.97, 1.03)

        po_records.append({
            "po_id": f"PO{po_id:05d}",
            "order_date": order_date.date(),
            "expected_delivery_date": expected_delivery.date(),
            "actual_delivery_date": actual_delivery.date(),
            "sku_id": product["sku_id"],
            "supplier_id": supplier_id,
            "location_id": random.choice(locations["location_id"].tolist()),
            "quantity_ordered": qty,
            "unit_cost": round(unit_cost, 2),
            "total_cost": round(qty * unit_cost, 2),
            "is_on_time": is_on_time,
            "lead_time_days": actual_lt,
            "delay_days": max(0, actual_lt - avg_lt) if not is_on_time else 0
        })
        po_id += 1
        # Next order ~4-6 weeks later
        order_date += timedelta(days=random.randint(28, 42))
        if order_date > datetime(2024, 12, 31):
            break

purchase_orders = pd.DataFrame(po_records)
print(f"[OK] Purchase orders generated: {len(purchase_orders):,}")

# ---------------------------------------------
# 8. SAVE ALL FILES
# ---------------------------------------------
suppliers.to_csv(os.path.join(OUTPUT_DIR, "suppliers.csv"), index=False)
products.to_csv(os.path.join(OUTPUT_DIR, "products.csv"), index=False)
locations.to_csv(os.path.join(OUTPUT_DIR, "locations.csv"), index=False)
date_dim.to_csv(os.path.join(OUTPUT_DIR, "date_dim.csv"), index=False)
sales.to_csv(os.path.join(OUTPUT_DIR, "sales.csv"), index=False)
inventory.to_csv(os.path.join(OUTPUT_DIR, "inventory.csv"), index=False)
purchase_orders.to_csv(os.path.join(OUTPUT_DIR, "purchase_orders.csv"), index=False)

print("\n[DONE] All datasets saved to /data directory")
print(f"  - suppliers.csv        : {len(suppliers)} rows")
print(f"  - products.csv         : {len(products)} rows")
print(f"  - locations.csv        : {len(locations)} rows")
print(f"  - date_dim.csv         : {len(date_dim)} rows")
print(f"  - sales.csv            : {len(sales):,} rows")
print(f"  - inventory.csv        : {len(inventory):,} rows")
print(f"  - purchase_orders.csv  : {len(purchase_orders):,} rows")
print("\nNOTE: All data is synthetic and simulated for educational purposes.")
print("   This does not represent any real company or organization.")
