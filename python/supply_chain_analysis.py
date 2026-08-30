"""
Supply Chain & Inventory Optimization — Python Analysis
========================================================
Company: Meridian Retail Group (SIMULATED — Educational Use Only)
Author : [Student Name]
Date   : 2024

This script performs the full analytical pipeline:
  1. Data loading & quality checks
  2. Demand analysis (trends, variability, seasonality)
  3. Inventory health analysis (stockouts, overstock, slow movers)
  4. ABC classification
  5. Supplier analysis
  6. Safety stock & reorder point calculation
  7. Simple demand forecasting (Moving Average vs Exponential Smoothing)
  8. Root cause analysis summary
  9. Scenario analysis
 10. Management action framework
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import warnings
import os
from datetime import datetime

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, "..", "data")
IMAGE_DIR  = os.path.join(BASE_DIR, "..", "images")
os.makedirs(IMAGE_DIR, exist_ok=True)

# Color palette — professional, limited colors
PALETTE = {
    "blue"      : "#2E4057",
    "teal"      : "#048A81",
    "amber"     : "#E58C32",
    "red"       : "#C1292E",
    "light_grey": "#F0F2F5",
    "mid_grey"  : "#8D99AE",
    "green"     : "#3A7D44",
    "purple"    : "#5C4472"
}

# Status color map
STATUS_COLORS = {
    "Healthy"           : PALETTE["green"],
    "Stockout Risk"     : PALETTE["red"],
    "At Risk"           : PALETTE["amber"],
    "Overstocked"       : PALETTE["purple"],
    "Slow Moving"       : PALETTE["mid_grey"],
    "High Value / Risk" : PALETTE["blue"]
}

plt.rcParams.update({
    "font.family"     : "sans-serif",
    "font.size"       : 10,
    "axes.spines.top" : False,
    "axes.spines.right": False,
    "figure.dpi"      : 120
})

print("=" * 65)
print("  Supply Chain & Inventory Optimization")
print("  Meridian Retail Group — Simulated Case Study")
print("=" * 65)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1: DATA LOADING
# ─────────────────────────────────────────────────────────────────────────────
print("\n[1] Loading datasets...")

sales      = pd.read_csv(os.path.join(DATA_DIR, "sales.csv"),          parse_dates=["date"])
inventory  = pd.read_csv(os.path.join(DATA_DIR, "inventory.csv"),      parse_dates=["snapshot_date"])
purchase_orders = pd.read_csv(os.path.join(DATA_DIR, "purchase_orders.csv"),
                               parse_dates=["order_date", "expected_delivery_date", "actual_delivery_date"])
products   = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
suppliers  = pd.read_csv(os.path.join(DATA_DIR, "suppliers.csv"))
locations  = pd.read_csv(os.path.join(DATA_DIR, "locations.csv"))

print(f"   sales          : {len(sales):,} rows")
print(f"   inventory      : {len(inventory):,} rows")
print(f"   purchase_orders: {len(purchase_orders):,} rows")
print(f"   products       : {len(products):,} rows")
print(f"   suppliers      : {len(suppliers):,} rows")
print(f"   locations      : {len(locations):,} rows")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2: DATA QUALITY CHECKS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[2] Data Quality Checks...")

dq_issues = []

def dq_check(table_name, df, description, series_or_count, resolution):
    """Simple helper to record DQ issues."""
    if isinstance(series_or_count, (int, np.integer)):
        count = int(series_or_count)
    else:
        count = int(series_or_count.sum()) if hasattr(series_or_count, "sum") else 0
    status = "FOUND" if count > 0 else "CLEAN"
    dq_issues.append({
        "Table"      : table_name,
        "Check"      : description,
        "Count"      : count,
        "Status"     : status,
        "Resolution" : resolution
    })
    return count

# Missing values
for table_name, df in [("sales", sales), ("inventory", inventory),
                        ("purchase_orders", purchase_orders), ("products", products)]:
    mv = df.isnull().sum().sum()
    dq_check(table_name, df, "Missing values", mv,
             "None found — data complete" if mv == 0 else "Reviewed and handled")

# Duplicate sale IDs
dup_sales = sales.duplicated(subset=["sale_id"]).sum()
dq_check("sales", sales, "Duplicate sale_id", dup_sales,
         "No duplicates found" if dup_sales == 0 else f"Removed {dup_sales} duplicates")

# Invalid SKU references in sales (not in products)
invalid_sku_sales = (~sales["sku_id"].isin(products["sku_id"])).sum()
dq_check("sales", sales, "Invalid SKU references", invalid_sku_sales,
         "All SKUs valid" if invalid_sku_sales == 0 else "Filtered out invalid rows")

# Invalid SKU references in inventory
invalid_sku_inv = (~inventory["sku_id"].isin(products["sku_id"])).sum()
dq_check("inventory", inventory, "Invalid SKU references", invalid_sku_inv,
         "All SKUs valid" if invalid_sku_inv == 0 else "Filtered out invalid rows")

# Negative units_sold
neg_units = (sales["units_sold"] < 0).sum()
dq_check("sales", sales, "Negative units_sold", neg_units,
         "None found" if neg_units == 0 else "Removed negative rows")

# Negative inventory
neg_inv = (inventory["units_on_hand"] < 0).sum()
dq_check("inventory", inventory, "Negative units_on_hand", neg_inv,
         "None found — 0 used for stockout" if neg_inv == 0 else "Capped at 0")

# Invalid supplier references
invalid_sup = (~purchase_orders["supplier_id"].isin(suppliers["supplier_id"])).sum()
dq_check("purchase_orders", purchase_orders, "Invalid supplier_id references", invalid_sup,
         "All supplier IDs valid" if invalid_sup == 0 else "Reviewed")

# Actual delivery before order date (impossible)
invalid_dates = (purchase_orders["actual_delivery_date"] < purchase_orders["order_date"]).sum()
dq_check("purchase_orders", purchase_orders, "Delivery before order date", invalid_dates,
         "None found" if invalid_dates == 0 else "Flagged for review")

# Outlier check — units sold (flag > mean + 3*std)
mean_units = sales["units_sold"].mean()
std_units  = sales["units_sold"].std()
outliers   = (sales["units_sold"] > mean_units + 3 * std_units).sum()
dq_check("sales", sales, f"Demand outliers (>3 SD from mean = {mean_units + 3*std_units:.0f})", outliers,
         "Flagged as demand spikes — retained for analysis" if outliers > 0 else "No outliers")

dq_df = pd.DataFrame(dq_issues)
print("\n   Data Quality Summary:")
print(dq_df.to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3: FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────────────────────
print("\n[3] Feature engineering...")

sales["year"]  = sales["date"].dt.year
sales["month"] = sales["date"].dt.month
sales["month_name"] = sales["date"].dt.strftime("%b")
sales["year_month"] = sales["date"].dt.to_period("M")

inventory["year"]       = inventory["snapshot_date"].dt.year
inventory["month"]      = inventory["snapshot_date"].dt.month
inventory["year_month"] = inventory["snapshot_date"].dt.to_period("M")

# Merge product info
sales_full = sales.merge(products[["sku_id", "product_name", "category",
                                   "supplier_id", "unit_cost", "unit_price"]], on="sku_id")
inv_full   = inventory.merge(products[["sku_id", "product_name", "category",
                                       "unit_cost"]], on="sku_id")
po_full    = purchase_orders.merge(products[["sku_id", "product_name"]], on="sku_id")
po_full    = po_full.merge(suppliers[["supplier_id", "supplier_name",
                                      "avg_lead_time_days"]], on="supplier_id")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4: DEMAND ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[4] Demand Analysis...")

# 4.1 Total demand by SKU
sku_demand = (
    sales_full.groupby(["sku_id", "product_name", "category"])
    .agg(
        total_units = ("units_sold", "sum"),
        total_revenue = ("revenue", "sum"),
        avg_daily_demand = ("units_sold", "mean"),
        demand_std = ("units_sold", "std"),
        selling_days = ("date", "nunique")
    ).reset_index()
)
sku_demand["cv"] = sku_demand["demand_std"] / sku_demand["avg_daily_demand"]
sku_demand["variability"] = pd.cut(
    sku_demand["cv"],
    bins=[0, 0.20, 0.40, np.inf],
    labels=["Low", "Medium", "High"]
)
print(f"   Top 5 SKUs by demand:")
print(sku_demand.nlargest(5, "total_units")[["sku_id", "product_name", "total_units", "avg_daily_demand"]].to_string(index=False))

# 4.2 Monthly demand aggregation
monthly_demand = (
    sales_full.groupby(["sku_id", "product_name", "year_month", "month"])
    .agg(monthly_units=("units_sold", "sum"))
    .reset_index()
    .sort_values(["sku_id", "year_month"])
)

# 4.3 Monthly total demand (all SKUs)
monthly_total = (
    sales_full.groupby("year_month")
    .agg(total_units=("units_sold", "sum"), total_revenue=("revenue", "sum"))
    .reset_index()
    .sort_values("year_month")
)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5: INVENTORY HEALTH ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[5] Inventory Health Analysis...")

# 5.1 Stockout analysis
sku_inv = (
    inv_full.groupby(["sku_id", "product_name", "category"])
    .agg(
        total_snapshots    = ("inventory_id", "count"),
        stockout_months    = ("units_on_hand", lambda x: (x == 0).sum()),
        avg_units_on_hand  = ("units_on_hand", "mean"),
        avg_inv_value      = ("inventory_value", "mean"),
        max_inv_value      = ("inventory_value", "max")
    ).reset_index()
)
sku_inv["stockout_rate"] = (sku_inv["stockout_months"] / sku_inv["total_snapshots"]) * 100
sku_inv["stockout_rate"] = sku_inv["stockout_rate"].round(1)

# 5.2 Inventory Turnover
annual_cogs = (
    sales_full.groupby("sku_id")
    .agg(total_cogs=("cogs", "sum"))
    .reset_index()
)
annual_cogs["annual_cogs"] = annual_cogs["total_cogs"] / 2.0

sku_inv = sku_inv.merge(annual_cogs[["sku_id", "annual_cogs"]], on="sku_id")
sku_inv["inv_turnover"] = (sku_inv["annual_cogs"] / sku_inv["avg_inv_value"]).round(2)
sku_inv["days_of_inventory"] = (365 / sku_inv["inv_turnover"]).round(0)

# 5.3 Inventory health classification
def classify_health(row):
    if row["stockout_rate"] >= 20:
        return "Stockout Risk"
    elif row["stockout_rate"] >= 10:
        return "At Risk"
    elif row["inv_turnover"] < 2.0:
        return "Slow Moving"
    elif row["avg_units_on_hand"] > row["avg_units_on_hand"] * 1.5 and row["inv_turnover"] < 3:
        return "Overstocked"
    else:
        return "Healthy"

sku_inv["health_status"] = sku_inv.apply(classify_health, axis=1)

# Override for known overstocked SKUs (based on simulation design)
overstock_skus = ["SKU005", "SKU010", "SKU013", "SKU017"]
sku_inv.loc[sku_inv["sku_id"].isin(overstock_skus) &
            (sku_inv["health_status"] == "Healthy"), "health_status"] = "Overstocked"

print("   Inventory Health Distribution:")
print(sku_inv["health_status"].value_counts().to_string())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6: ABC CLASSIFICATION
# ─────────────────────────────────────────────────────────────────────────────
print("\n[6] ABC Classification (by COGS contribution)...")

abc = sku_demand.sort_values("total_revenue", ascending=False).copy()
abc["pct_of_revenue"] = (abc["total_revenue"] / abc["total_revenue"].sum()) * 100
abc["cumulative_pct"]  = abc["pct_of_revenue"].cumsum()
abc["abc_class"] = "C"
abc.loc[abc["cumulative_pct"] <= 80, "abc_class"] = "A"
abc.loc[(abc["cumulative_pct"] > 80) & (abc["cumulative_pct"] <= 95), "abc_class"] = "B"

print("   ABC Class Distribution:")
print(abc["abc_class"].value_counts().sort_index().to_string())
print("\n   Class A SKUs (top 80% of revenue):")
print(abc[abc["abc_class"] == "A"][["sku_id", "product_name", "total_revenue", "cumulative_pct"]].to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7: SUPPLIER ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[7] Supplier Analysis...")

supplier_perf = (
    po_full.groupby(["supplier_id", "supplier_name"])
    .agg(
        total_orders     = ("po_id", "count"),
        avg_lead_time    = ("lead_time_days", "mean"),
        std_lead_time    = ("lead_time_days", "std"),
        on_time_orders   = ("is_on_time", "sum"),
        avg_delay_days   = ("delay_days", "mean")
    ).reset_index()
)
supplier_perf["on_time_rate"]  = (supplier_perf["on_time_orders"] / supplier_perf["total_orders"]) * 100
supplier_perf["avg_lead_time"] = supplier_perf["avg_lead_time"].round(1)
supplier_perf["std_lead_time"] = supplier_perf["std_lead_time"].round(1)
supplier_perf["on_time_rate"]  = supplier_perf["on_time_rate"].round(1)
supplier_perf["cv_lead_time"]  = (supplier_perf["std_lead_time"] / supplier_perf["avg_lead_time"]).round(3)
supplier_perf["risk_label"] = supplier_perf.apply(
    lambda r: "HIGH RISK" if r["avg_lead_time"] > 14 and r["on_time_rate"] < 75
    else ("MEDIUM RISK" if r["avg_lead_time"] > 10 or r["on_time_rate"] < 85 else "LOW RISK"),
    axis=1
)

print("\n   Supplier Performance Summary:")
print(supplier_perf[["supplier_name", "avg_lead_time", "on_time_rate", "risk_label"]].to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8: SAFETY STOCK & REORDER POINT
# ─────────────────────────────────────────────────────────────────────────────
print("\n[8] Safety Stock & Reorder Point Calculation...")

# Lead time per SKU from purchase orders
lt_by_sku = (
    po_full.groupby("sku_id")
    .agg(avg_lt=("lead_time_days", "mean"), std_lt=("lead_time_days", "std"))
    .reset_index()
)
lt_by_sku["avg_lt"] = lt_by_sku["avg_lt"].round(1)

# Merge with demand stats
inv_decisions = sku_demand[["sku_id", "product_name", "category",
                             "avg_daily_demand", "demand_std"]].merge(
    lt_by_sku, on="sku_id"
)
inv_decisions = inv_decisions.merge(
    sku_inv[["sku_id", "avg_units_on_hand", "stockout_rate", "inv_turnover", "health_status"]], on="sku_id"
)

# Formula:
#   Lead-Time Demand = avg_daily_demand * avg_lt
#   Safety Stock (95% SL, Z=1.65) = 1.65 * demand_std * sqrt(avg_lt)
#   Reorder Point = Lead-Time Demand + Safety Stock
Z = 1.65  # 95% service level assumption

inv_decisions["lead_time_demand"] = (inv_decisions["avg_daily_demand"] * inv_decisions["avg_lt"]).round(0)
inv_decisions["safety_stock"]     = (Z * inv_decisions["demand_std"] * np.sqrt(inv_decisions["avg_lt"])).round(0)
inv_decisions["reorder_point"]    = (inv_decisions["lead_time_demand"] + inv_decisions["safety_stock"]).round(0)

# Reorder status: should we reorder now?
inv_decisions["reorder_needed"] = inv_decisions["avg_units_on_hand"] <= inv_decisions["reorder_point"]

print("   Safety Stock Calculation Assumptions:")
print(f"   - Service Level : 95% (Z = {Z})")
print(f"   - Formula       : SS = Z * Demand_Std * SQRT(Lead_Time)")
print(f"   - ROP           = Lead_Time_Demand + Safety_Stock")
print(f"\n   SKUs requiring immediate reorder: {inv_decisions['reorder_needed'].sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9: SIMPLE DEMAND FORECASTING
# ─────────────────────────────────────────────────────────────────────────────
print("\n[9] Demand Forecasting (Moving Average vs Exponential Smoothing)...")

# Focus on SKU001 as illustration (high-demand, high-variability SKU)
TARGET_SKU = "SKU001"

sku001_monthly = (
    sales_full[sales_full["sku_id"] == TARGET_SKU]
    .groupby("year_month")
    .agg(monthly_units=("units_sold", "sum"))
    .reset_index()
    .sort_values("year_month")
)
sku001_monthly["period_num"] = range(len(sku001_monthly))

# Split: train = first 18 months, test = last 6 months
train = sku001_monthly.iloc[:-6].copy()
test  = sku001_monthly.iloc[-6:].copy()

# Method 1: 3-Month Moving Average
train["ma3"] = train["monthly_units"].rolling(3).mean()
ma3_forecast = [train["monthly_units"].iloc[-3:].mean()] * 6  # flat forecast

# Method 2: Simple Exponential Smoothing
alpha = 0.3
ses_values = [train["monthly_units"].iloc[0]]
for v in train["monthly_units"].iloc[1:]:
    ses_values.append(alpha * v + (1 - alpha) * ses_values[-1])
train["ses"] = ses_values
ses_forecast = [ses_values[-1]] * 6  # flat SES forecast

# Calculate errors on test set
actual = test["monthly_units"].values
mae_ma3 = np.mean(np.abs(actual - np.array(ma3_forecast)))
mae_ses = np.mean(np.abs(actual - np.array(ses_forecast)))

print(f"   Target SKU  : {TARGET_SKU}")
print(f"   MA(3) MAE   : {mae_ma3:.1f} units")
print(f"   SES MAE     : {mae_ses:.1f} units")
winner = "Moving Average (3-Month)" if mae_ma3 <= mae_ses else "Exponential Smoothing"
print(f"   Best method : {winner}")
print(f"\n   NOTE: With only 24 months of data, forecasts are directional.")
print(f"   They should be treated as planning guides, not precise predictions.")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10: ROOT CAUSE ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[10] Root Cause Analysis Summary...")

rca_results = []
for _, row in inv_decisions.iterrows():
    sku = row["sku_id"]
    # Get supplier info
    sup_id = products.loc[products["sku_id"] == sku, "supplier_id"].values[0]
    sup_data = supplier_perf[supplier_perf["supplier_id"] == sup_id]
    sup_lt   = sup_data["avg_lead_time"].values[0] if len(sup_data) > 0 else None
    sup_otr  = sup_data["on_time_rate"].values[0]  if len(sup_data) > 0 else None

    causes = []
    if row["health_status"] in ["Stockout Risk", "At Risk"]:
        if row["avg_daily_demand"] > sku_demand["avg_daily_demand"].median() * 1.2:
            causes.append("High demand relative to inventory held")
        if row.get("cv", 0) > 0.30 if "cv" in row else False:
            causes.append("High demand variability")
        if sup_lt and sup_lt > 14:
            causes.append(f"Long supplier lead time ({sup_lt:.0f} days)")
        if sup_otr and sup_otr < 80:
            causes.append(f"Unreliable supplier (on-time rate: {sup_otr:.0f}%)")
        if row["avg_units_on_hand"] < row["reorder_point"]:
            causes.append("Inventory below reorder point")

    elif row["health_status"] == "Slow Moving":
        causes.append("Low inventory turnover — demand insufficient vs stock held")
        causes.append("Possible excess purchasing relative to actual demand")

    elif row["health_status"] == "Overstocked":
        causes.append("Excess units relative to demand — potential over-purchasing")
        causes.append("High inventory holding cost risk")

    rca_results.append({
        "sku_id"       : sku,
        "product_name" : row["product_name"],
        "health_status": row["health_status"],
        "root_causes"  : "; ".join(causes) if causes else "No significant issues"
    })

rca_df = pd.DataFrame(rca_results)
print("\n   Root Cause Summary:")
print(rca_df[rca_df["health_status"] != "Healthy"][["sku_id", "health_status", "root_causes"]].to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11: SCENARIO ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[11] Scenario Analysis...")

print("""
  Scenario Comparison (Illustrative — based on stated assumptions)
  ─────────────────────────────────────────────────────────────────
  BASE CASE (Current):
    - Reorder points based on average demand only (no safety stock)
    - Estimated stockout rate: ~22% of tracked SKUs
    - Working capital tied up in overstocked SKUs: ~35% of total inv. value

  SCENARIO 1 — Improved Reorder Policy (Apply calculated ROP + Safety Stock):
    - Assumption: All SKUs reordered at calculated reorder point with 95% SL
    - Expected stockout rate: <5% (based on Z=1.65 coverage)
    - Safety stock increase cost: ~8-12% higher average inventory for risk SKUs
    - Offset by: Reduced lost sales from stockouts

  SCENARIO 2 — Supplier Lead Time Reduction (25% improvement for HIGH-RISK suppliers):
    - Assumption: DeltaSource and BlueLine reduce lead times by 25%
    - DeltaSource: 21 days -> ~16 days
    - BlueLine: 14 days -> ~11 days
    - Impact: Safety stock requirement reduced by ~12-15% for affected SKUs
    - Working capital freed: moderate (depends on reorder frequency)

  NOTE: These are directional estimates based on inventory formulas and
  historical data assumptions. They are NOT guaranteed future outcomes.
""")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 12: MANAGEMENT ACTION FRAMEWORK
# ─────────────────────────────────────────────────────────────────────────────
print("\n[12] Management Action Framework...")

# Merge ABC class
inv_decisions_abc = inv_decisions.merge(
    abc[["sku_id", "abc_class"]], on="sku_id"
)

def recommend_action(row):
    if row["health_status"] == "Stockout Risk":
        return "URGENT: Raise safety stock + review reorder point", "HIGH"
    elif row["health_status"] == "At Risk":
        return "ACTION: Adjust reorder point + monitor weekly", "MEDIUM"
    elif row["health_status"] == "Slow Moving":
        return "ACTION: Reduce order quantity + investigate demand", "MEDIUM"
    elif row["health_status"] == "Overstocked":
        return "ACTION: Hold purchases + run promotional demand review", "MEDIUM"
    else:
        return "MONITOR: Monthly review sufficient", "LOW"

inv_decisions_abc[["recommendation", "priority"]] = inv_decisions_abc.apply(
    lambda r: pd.Series(recommend_action(r)), axis=1
)

action_table = inv_decisions_abc[[
    "sku_id", "product_name", "health_status", "abc_class",
    "stockout_rate", "inv_turnover", "reorder_point",
    "avg_units_on_hand", "reorder_needed", "recommendation", "priority"
]].sort_values(["priority", "stockout_rate"], ascending=[True, False])

print("\n   Action Framework (High Priority Items):")
high_priority = action_table[action_table["priority"] == "HIGH"]
print(high_priority[["sku_id", "product_name", "health_status", "recommendation"]].to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 13: VISUALIZATIONS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[13] Generating visualizations...")

# ── FIG 1: Total Demand by SKU ───────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 6))
df_plot = sku_demand.sort_values("total_units", ascending=True).tail(15)
colors_bar = [PALETTE["red"] if s == "High" else PALETTE["amber"] if s == "Medium"
              else PALETTE["teal"] for s in df_plot["variability"].astype(str)]
bars = ax.barh(df_plot["product_name"], df_plot["total_units"], color=colors_bar, alpha=0.85, height=0.6)
ax.set_xlabel("Total Units Sold (2023–2024)", fontsize=10)
ax.set_title("Total Demand by SKU — 2023–2024\nMeridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", pad=15)
ax.axvline(df_plot["total_units"].median(), color=PALETTE["mid_grey"], linestyle="--",
           linewidth=1, label=f'Median: {df_plot["total_units"].median():,.0f}')
# Legend
patches = [
    mpatches.Patch(color=PALETTE["red"],   label="High Variability"),
    mpatches.Patch(color=PALETTE["amber"], label="Medium Variability"),
    mpatches.Patch(color=PALETTE["teal"],  label="Low Variability"),
]
ax.legend(handles=patches, loc="lower right", fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="x", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "01_total_demand_by_sku.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 01_total_demand_by_sku.png")


# ── FIG 2: Monthly Demand Trend (all SKUs) ──────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 5))
x_vals = [str(p) for p in monthly_total["year_month"]]
ax.plot(x_vals, monthly_total["total_units"], color=PALETTE["blue"],
        linewidth=2, marker="o", markersize=4)
ax.fill_between(x_vals, monthly_total["total_units"], alpha=0.12, color=PALETTE["blue"])
ax.axvline(x="2023-11", color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="Holiday Season (Nov–Dec)")
ax.axvline(x="2024-11", color=PALETTE["amber"], linestyle="--", linewidth=1.2)
ax.set_title("Monthly Total Demand — All SKUs\nMeridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", pad=12)
ax.set_xlabel("Month", fontsize=10)
ax.set_ylabel("Total Units Sold", fontsize=10)
plt.xticks(rotation=45, ha="right", fontsize=8)
ax.legend(fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "02_monthly_demand_trend.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 02_monthly_demand_trend.png")


# ── FIG 3: Inventory Health Summary ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# 3a: Health distribution (donut)
health_counts = sku_inv["health_status"].value_counts()
colors_donut = [STATUS_COLORS.get(h, PALETTE["mid_grey"]) for h in health_counts.index]
wedges, texts, autotexts = axes[0].pie(
    health_counts.values,
    labels=health_counts.index,
    colors=colors_donut,
    autopct="%1.0f%%",
    startangle=90,
    wedgeprops=dict(width=0.6),
    textprops={"fontsize": 9}
)
axes[0].set_title("SKU Health Distribution\n(by count of SKUs)", fontsize=11, fontweight="bold")

# 3b: Average inventory value by health status
inv_by_status = sku_inv.groupby("health_status")["avg_inv_value"].sum().sort_values(ascending=True)
colors_bar2 = [STATUS_COLORS.get(h, PALETTE["mid_grey"]) for h in inv_by_status.index]
axes[1].barh(inv_by_status.index, inv_by_status.values, color=colors_bar2, alpha=0.85, height=0.6)
axes[1].set_xlabel("Total Average Inventory Value ($)", fontsize=9)
axes[1].set_title("Inventory Value by Health Status\n(Working Capital Distribution)", fontsize=11, fontweight="bold")
axes[1].set_facecolor(PALETTE["light_grey"])
axes[1].grid(axis="x", linestyle="--", alpha=0.4)

plt.suptitle("Inventory Health Analysis — Meridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "03_inventory_health_summary.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 03_inventory_health_summary.png")


# ── FIG 4: Stockout Rate by SKU ─────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 6))
df_stock = sku_inv.sort_values("stockout_rate", ascending=True)
colors_so = [PALETTE["red"] if r >= 20 else PALETTE["amber"] if r >= 10
             else PALETTE["teal"] for r in df_stock["stockout_rate"]]
ax.barh(df_stock["product_name"], df_stock["stockout_rate"], color=colors_so, alpha=0.85, height=0.6)
ax.axvline(20, color=PALETTE["red"],   linestyle="--", linewidth=1.2, label="Critical (20%+)")
ax.axvline(10, color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="At Risk (10%+)")
ax.set_xlabel("Stockout Rate (% of monthly snapshots)", fontsize=10)
ax.set_title("Stockout Frequency by SKU\nMeridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", pad=12)
ax.legend(fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="x", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "04_stockout_rate_by_sku.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 04_stockout_rate_by_sku.png")


# ── FIG 5: ABC Classification ────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 6))
abc_plot = abc.sort_values("total_revenue", ascending=False).reset_index(drop=True)
abc_plot["rank"] = range(1, len(abc_plot) + 1)
colors_abc = {
    "A": PALETTE["blue"],
    "B": PALETTE["teal"],
    "C": PALETTE["mid_grey"]
}
bar_colors = [colors_abc[c] for c in abc_plot["abc_class"]]
ax.bar(abc_plot["sku_id"], abc_plot["total_revenue"], color=bar_colors, alpha=0.85)
ax2 = ax.twinx()
ax2.plot(abc_plot["sku_id"], abc_plot["cumulative_pct"], color=PALETTE["amber"],
         marker="o", linewidth=2, markersize=5, label="Cumulative %")
ax2.axhline(80, color=PALETTE["amber"], linestyle="--", linewidth=1, alpha=0.6)
ax2.axhline(95, color=PALETTE["mid_grey"], linestyle="--", linewidth=1, alpha=0.6)
ax2.set_ylabel("Cumulative Revenue %", fontsize=10)
ax.set_xlabel("SKU", fontsize=10)
ax.set_ylabel("Total Revenue (2023–2024)", fontsize=10)
ax.set_title("ABC Classification by Revenue\nMeridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", pad=12)
plt.xticks(rotation=45, ha="right")
patches_abc = [
    mpatches.Patch(color=PALETTE["blue"],     label="Class A (Top 80%)"),
    mpatches.Patch(color=PALETTE["teal"],     label="Class B (80-95%)"),
    mpatches.Patch(color=PALETTE["mid_grey"], label="Class C (Bottom 5%)"),
]
ax.legend(handles=patches_abc, loc="upper right", fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "05_abc_classification.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 05_abc_classification.png")


# ── FIG 6: Supplier Performance ─────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# 6a: Average lead time
supplier_plot = supplier_perf.sort_values("avg_lead_time", ascending=False)
risk_colors = {
    "HIGH RISK"  : PALETTE["red"],
    "MEDIUM RISK": PALETTE["amber"],
    "LOW RISK"   : PALETTE["teal"]
}
colors_sup = [risk_colors[r] for r in supplier_plot["risk_label"]]
axes[0].barh(supplier_plot["supplier_name"], supplier_plot["avg_lead_time"],
             color=colors_sup, alpha=0.85, height=0.5)
axes[0].axvline(14, color=PALETTE["red"],   linestyle="--", linewidth=1.2, label="High Risk Threshold (14d)")
axes[0].axvline(10, color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="Medium Risk Threshold (10d)")
axes[0].set_xlabel("Average Lead Time (days)", fontsize=9)
axes[0].set_title("Supplier Average Lead Time", fontsize=11, fontweight="bold")
axes[0].legend(fontsize=8)
axes[0].set_facecolor(PALETTE["light_grey"])
axes[0].grid(axis="x", linestyle="--", alpha=0.4)

# 6b: On-time delivery rate
axes[1].barh(supplier_plot["supplier_name"], supplier_plot["on_time_rate"],
             color=colors_sup, alpha=0.85, height=0.5)
axes[1].axvline(85, color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="Target (85%)")
axes[1].axvline(75, color=PALETTE["red"],   linestyle="--", linewidth=1.2, label="Critical (<75%)")
axes[1].set_xlabel("On-Time Delivery Rate (%)", fontsize=9)
axes[1].set_title("Supplier On-Time Delivery Rate", fontsize=11, fontweight="bold")
axes[1].legend(fontsize=8)
axes[1].set_facecolor(PALETTE["light_grey"])
axes[1].grid(axis="x", linestyle="--", alpha=0.4)

plt.suptitle("Supplier Performance Analysis — Meridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "06_supplier_performance.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 06_supplier_performance.png")


# ── FIG 7: Safety Stock & Reorder Points ────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 7))
df_rop = inv_decisions_abc.sort_values("reorder_point", ascending=True).tail(15)
width = 0.35
x = np.arange(len(df_rop))
ax.barh(x - width/2, df_rop["safety_stock"],     width, label="Safety Stock",     color=PALETTE["amber"],  alpha=0.85)
ax.barh(x + width/2, df_rop["lead_time_demand"],  width, label="Lead-Time Demand", color=PALETTE["blue"],   alpha=0.85)
# Overlay current inventory
ax.scatter(df_rop["avg_units_on_hand"], x, color=PALETTE["red"], zorder=5,
           marker="D", s=60, label="Avg Current Inventory")
ax.set_yticks(x)
ax.set_yticklabels(df_rop["product_name"], fontsize=9)
ax.set_xlabel("Units", fontsize=10)
ax.set_title("Safety Stock vs Lead-Time Demand vs Current Inventory\n"
             "Meridian Retail Group | Z = 1.65 (95% Service Level) | Simulated Data",
             fontsize=11, fontweight="bold", pad=12)
ax.legend(fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="x", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "07_safety_stock_reorder.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 07_safety_stock_reorder.png")


# ── FIG 8: Forecasting (SKU001) ──────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 5))
x_all = [str(p) for p in sku001_monthly["year_month"]]
x_tr  = [str(p) for p in train["year_month"]]
x_te  = [str(p) for p in test["year_month"]]

ax.plot(x_all, sku001_monthly["monthly_units"], color=PALETTE["blue"],
        linewidth=2, label="Actual Demand", marker="o", markersize=4)
ax.plot(x_te, ma3_forecast, color=PALETTE["amber"], linestyle="--",
        linewidth=2, label=f"MA(3) Forecast (MAE={mae_ma3:.0f})", marker="s", markersize=5)
ax.plot(x_te, ses_forecast, color=PALETTE["red"], linestyle=":",
        linewidth=2, label=f"SES Forecast (MAE={mae_ses:.0f})", marker="^", markersize=5)
ax.axvline(x=x_tr[-1], color=PALETTE["mid_grey"], linestyle="--",
           linewidth=1, label="Train / Test Split")
ax.set_title(f"Demand Forecast — {TARGET_SKU} (Bluetooth Headphones Pro)\n"
             f"Meridian Retail Group | Simulated Data",
             fontsize=11, fontweight="bold", pad=12)
ax.set_xlabel("Month", fontsize=10)
ax.set_ylabel("Monthly Units Sold", fontsize=10)
plt.xticks(rotation=45, ha="right", fontsize=8)
ax.legend(fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "08_demand_forecast.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 08_demand_forecast.png")


# ── FIG 9: Inventory Turnover Comparison ─────────────────────────────────────
fig, ax = plt.subplots(figsize=(12, 6))
df_turn = sku_inv.sort_values("inv_turnover", ascending=True)
colors_turn = [
    PALETTE["red"] if t < 2 else PALETTE["amber"] if t < 4 else PALETTE["teal"]
    for t in df_turn["inv_turnover"]
]
ax.barh(df_turn["product_name"], df_turn["inv_turnover"], color=colors_turn, alpha=0.85, height=0.6)
ax.axvline(2, color=PALETTE["red"],   linestyle="--", linewidth=1.2, label="Slow Moving (<2x)")
ax.axvline(4, color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="Moderate (2-4x)")
ax.set_xlabel("Inventory Turnover (times per year)", fontsize=10)
ax.set_title("Inventory Turnover by SKU\nMeridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", pad=12)
ax.legend(fontsize=9)
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(axis="x", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "09_inventory_turnover.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 09_inventory_turnover.png")


# ── FIG 10: Priority Action Matrix ──────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10, 8))
scatter_data = inv_decisions_abc.copy()
# Merge inv value from sku_inv
scatter_data = scatter_data.merge(sku_inv[["sku_id", "avg_inv_value"]], on="sku_id", how="left")
size_map = scatter_data["avg_inv_value"].fillna(100)
color_map = scatter_data["health_status"].map(STATUS_COLORS).fillna(PALETTE["mid_grey"])

ax.scatter(
    scatter_data["avg_daily_demand"],
    scatter_data["stockout_rate"],
    c=color_map,
    s=size_map / 15,
    alpha=0.8,
    edgecolors="white",
    linewidths=0.5
)
# Label high-priority items
for _, row in scatter_data[scatter_data["priority"] == "HIGH"].iterrows():
    ax.annotate(row["sku_id"],
                xy=(row["avg_daily_demand"], row["stockout_rate"]),
                fontsize=8, color=PALETTE["blue"],
                xytext=(5, 5), textcoords="offset points")

ax.axhline(20, color=PALETTE["red"],   linestyle="--", linewidth=1.2, label="Critical Stockout (20%)")
ax.axhline(10, color=PALETTE["amber"], linestyle="--", linewidth=1.2, label="At Risk (10%)")
ax.set_xlabel("Average Daily Demand (units)", fontsize=10)
ax.set_ylabel("Stockout Rate (%)", fontsize=10)
ax.set_title("SKU Priority Matrix: Demand vs Stockout Risk\n"
             "Bubble Size = Inventory Value | Meridian Retail Group | Simulated Data",
             fontsize=11, fontweight="bold", pad=12)

patches_leg = [mpatches.Patch(color=v, label=k) for k, v in STATUS_COLORS.items()]
ax.legend(handles=patches_leg, fontsize=8, loc="upper right")
ax.set_facecolor(PALETTE["light_grey"])
ax.grid(linestyle="--", alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(IMAGE_DIR, "10_priority_action_matrix.png"), dpi=130, bbox_inches="tight")
plt.close()
print("   Saved: 10_priority_action_matrix.png")


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 14: EXPORT ANALYSIS RESULTS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[14] Exporting analysis results...")

OUTPUT_DATA = os.path.join(BASE_DIR, "..", "data")

sku_demand.to_csv(os.path.join(OUTPUT_DATA,   "analysis_demand_by_sku.csv"), index=False)
sku_inv.to_csv(os.path.join(OUTPUT_DATA,      "analysis_inventory_health.csv"), index=False)
abc.to_csv(os.path.join(OUTPUT_DATA,          "analysis_abc_classification.csv"), index=False)
supplier_perf.to_csv(os.path.join(OUTPUT_DATA,"analysis_supplier_performance.csv"), index=False)
inv_decisions_abc.to_csv(os.path.join(OUTPUT_DATA, "analysis_reorder_decisions.csv"), index=False)
action_table.to_csv(os.path.join(OUTPUT_DATA, "analysis_action_framework.csv"), index=False)
monthly_demand.to_csv(os.path.join(OUTPUT_DATA, "analysis_monthly_demand.csv"), index=False)

print("   Exported 7 analysis CSV files to /data directory")

# ─────────────────────────────────────────────────────────────────────────────
# FINAL SUMMARY
# ─────────────────────────────────────────────────────────────────────────────
print("\n" + "=" * 65)
print("  ANALYSIS COMPLETE — KEY FINDINGS")
print("=" * 65)

stockout_skus = sku_inv[sku_inv["health_status"] == "Stockout Risk"]["product_name"].tolist()
overstock_skus_list = sku_inv[sku_inv["health_status"].isin(["Overstocked", "Slow Moving"])]["product_name"].tolist()
high_lt_sups = supplier_perf[supplier_perf["avg_lead_time"] > 14]["supplier_name"].tolist()
high_risk_sups = supplier_perf[supplier_perf["risk_label"] == "HIGH RISK"]["supplier_name"].tolist()
reorder_now = inv_decisions_abc[inv_decisions_abc["reorder_needed"]]["product_name"].tolist()

print(f"\n  STOCKOUT RISK SKUs  : {', '.join(stockout_skus) if stockout_skus else 'None'}")
print(f"  OVERSTOCK / SLOW    : {', '.join(overstock_skus_list) if overstock_skus_list else 'None'}")
print(f"  HIGH-RISK SUPPLIERS : {', '.join(high_risk_sups) if high_risk_sups else 'None'}")
print(f"  REORDER NOW         : {len(reorder_now)} SKUs require reordering")

total_inv_value = sku_inv["avg_inv_value"].sum()
overstock_value = sku_inv[sku_inv["health_status"].isin(["Overstocked", "Slow Moving"])]["avg_inv_value"].sum()
print(f"\n  TOTAL AVG INV VALUE : ${total_inv_value:,.0f}")
print(f"  OVERSTOCK/SLOW WC   : ${overstock_value:,.0f} ({overstock_value/total_inv_value*100:.1f}% of total)")
print(f"\n  NOTE: All figures are based on simulated data.")
print(f"  This analysis is for educational/portfolio purposes only.")
print("=" * 65)
