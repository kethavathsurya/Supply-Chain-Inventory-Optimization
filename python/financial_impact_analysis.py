"""
Financial Impact Analysis — Meridian Retail Group
===================================================
SIMULATED DATA — Educational Portfolio Project

This module answers the question every business stakeholder asks:
"How much does this actually cost us?"

It calculates:
  1. Estimated annual gross margin at risk from stockouts (by SKU)
  2. Working capital trapped in overstocked SKUs
  3. Safety stock investment required to fix stockout SKUs
  4. Net financial opportunity (working capital freed minus safety stock cost)
  5. Priority score combining financial impact + ABC class + stockout severity

All figures are based on synthetic data and stated assumptions.
They are analytical estimates, not audited financial results.

ASSUMPTIONS (document clearly for interview):
  - Gross margin = (unit_price - unit_cost) / unit_price
  - Stockout cost = avg daily demand × stockout rate × 365 × unit price × gross margin
    → This estimates the gross profit lost when an item is out of stock
    → Assumes demand is LOST (not back-ordered) during stockout periods
  - Working capital trap = avg inventory value for overstocked SKUs
    → Reduction target: 40% of overstock value (conservative, achievable in 90 days)
  - Safety stock investment = additional safety stock units × unit cost
  - Holding cost = 20% of inventory value per year (industry standard assumption)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os
import sys

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, "..", "data")
IMG_DIR   = os.path.join(BASE_DIR, "..", "images")
os.makedirs(IMG_DIR, exist_ok=True)

PALETTE = {
    "blue": "#2E4057", "teal": "#048A81", "amber": "#E58C32",
    "red": "#C1292E",  "green": "#3A7D44", "grey": "#8D99AE",
    "light": "#F4F6FA"
}

plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 130
})

# ─────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 65)
print("  FINANCIAL IMPACT ANALYSIS — Meridian Retail Group")
print("  NOTE: All figures from simulated/synthetic data")
print("=" * 65)

sales      = pd.read_csv(os.path.join(DATA_DIR, "sales.csv"),     parse_dates=["date"])
inventory  = pd.read_csv(os.path.join(DATA_DIR, "inventory.csv"), parse_dates=["snapshot_date"])
products   = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
purchase_orders = pd.read_csv(os.path.join(DATA_DIR, "purchase_orders.csv"),
                              parse_dates=["order_date","actual_delivery_date","expected_delivery_date"])

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1: GROSS MARGIN BY SKU
# ─────────────────────────────────────────────────────────────────────────────
products["gross_margin_pct"] = (
    (products["unit_price"] - products["unit_cost"]) / products["unit_price"]
).round(4)
products["gross_margin_$"]  = (products["unit_price"] - products["unit_cost"]).round(2)

print("\n[1] Gross Margin by Product:")
margin_tbl = products[["sku_id","product_name","unit_cost","unit_price",
                        "gross_margin_pct","gross_margin_$"]].sort_values(
    "gross_margin_pct", ascending=False)
print(margin_tbl.to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2: DEMAND STATS PER SKU
# ─────────────────────────────────────────────────────────────────────────────
daily_sku = (
    sales.groupby(["sku_id","date"])["units_sold"].sum()
    .reset_index()
    .groupby("sku_id")
    .agg(avg_daily_demand=("units_sold","mean"),
         demand_std=("units_sold","std"),
         selling_days=("date","nunique"))
    .reset_index()
)

# Aggregate across all locations per snapshot_date first, then average across months
# STOCKOUT DEFINITION: any location stocks out = lost sales for customers in that region
# INVENTORY VALUE: sum all locations (total capital held)
inv_by_sku_month = (
    inventory.groupby(["sku_id","snapshot_date"])
    .agg(total_units_on_hand=("units_on_hand","sum"),
         total_inv_value=("inventory_value","sum"),
         has_any_stockout=("units_on_hand", lambda x: (x==0).any()))
    .reset_index()
)

stockout_stats = (
    inv_by_sku_month.groupby("sku_id")
    .agg(total_snapshots=("snapshot_date","count"),
         stockout_months=("has_any_stockout","sum"),
         avg_inv_value=("total_inv_value","mean"),
         avg_units_on_hand=("total_units_on_hand","mean"))
    .reset_index()
)
stockout_stats["stockout_rate"] = (
    stockout_stats["stockout_months"] / stockout_stats["total_snapshots"]
).round(4)


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4: INVENTORY TURNOVER
# ─────────────────────────────────────────────────────────────────────────────
annual_cogs = (
    sales.merge(products[["sku_id","unit_cost"]], on="sku_id")
    .groupby("sku_id")["cogs"].sum()
    .reset_index()
    .rename(columns={"cogs":"total_cogs_2yr"})
)
annual_cogs["annual_cogs"] = annual_cogs["total_cogs_2yr"] / 2

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5: SUPPLIER LEAD TIME PER SKU
# ─────────────────────────────────────────────────────────────────────────────
lt_sku = (
    purchase_orders.groupby("sku_id")
    .agg(avg_lt=("lead_time_days","mean"),
         std_lt=("lead_time_days","std"),
         on_time_rate=("is_on_time","mean"))
    .reset_index()
)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6: COMBINED ANALYSIS TABLE
# ─────────────────────────────────────────────────────────────────────────────
analysis = (
    products[["sku_id","product_name","category","unit_price","unit_cost",
               "gross_margin_pct","gross_margin_$","abc_manual_label"]]
    .merge(daily_sku, on="sku_id")
    .merge(stockout_stats, on="sku_id")
    .merge(annual_cogs[["sku_id","annual_cogs"]], on="sku_id")
    .merge(lt_sku, on="sku_id")
)
analysis["inv_turnover"] = (
    analysis["annual_cogs"] / analysis["avg_inv_value"].replace(0, np.nan)
).round(2)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7: COST OF STOCKOUTS — ESTIMATED ANNUAL GROSS PROFIT AT RISK
# ─────────────────────────────────────────────────────────────────────────────
# Formula:
#   Gross Profit at Risk = avg_daily_demand × stockout_rate × 365 × gross_margin_$
#
# ASSUMPTION:
#   When a SKU is out of stock, the sale is LOST (not back-ordered).
#   This is reasonable for consumer electronics where customers buy from competitors.
#   If back-ordering is the norm, this overstates the cost.

HOLDING_COST_RATE = 0.20   # 20% of inventory value per year (standard assumption)

analysis["annual_gp_at_risk"] = (
    analysis["avg_daily_demand"]
    * analysis["stockout_rate"]
    * 365
    * analysis["gross_margin_$"]
).round(0)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8: WORKING CAPITAL TRAPPED IN OVERSTOCK
# ─────────────────────────────────────────────────────────────────────────────
# Identify overstocked SKUs: turnover < 2x/year
analysis["is_overstocked"] = analysis["inv_turnover"] < 2.0

# Annual holding cost of trapped capital
analysis["annual_holding_cost"] = (
    analysis["avg_inv_value"] * HOLDING_COST_RATE
).round(0)

overstock_df = analysis[analysis["is_overstocked"]].copy()
overstock_df["capital_reduction_opportunity"] = (
    overstock_df["avg_inv_value"] * 0.40  # Conservative 40% reduction target
).round(0)
overstock_df["holding_cost_saved"] = (
    overstock_df["capital_reduction_opportunity"] * HOLDING_COST_RATE
).round(0)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9: SAFETY STOCK INVESTMENT REQUIRED
# ─────────────────────────────────────────────────────────────────────────────
# Current vs recommended safety stock
Z = 1.65  # 95% service level

analysis["recommended_ss"] = (
    Z * analysis["demand_std"] * np.sqrt(analysis["avg_lt"])
).round(0)
analysis["current_implied_ss"] = (
    analysis["avg_units_on_hand"] - analysis["avg_daily_demand"] * analysis["avg_lt"]
).clip(lower=0).round(0)
analysis["ss_gap_units"] = (
    analysis["recommended_ss"] - analysis["current_implied_ss"]
).round(0)
analysis["ss_investment_required"] = (
    analysis["ss_gap_units"].clip(lower=0) * analysis["unit_cost"]
).round(0)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10: PRIORITY SCORE (Replaces generic HIGH/MEDIUM/LOW)
# ─────────────────────────────────────────────────────────────────────────────
# Priority Score Formula (documented for interview):
#   = (Stockout Rate × 40)          → severity of availability problem
#   + (GP at Risk / 1000 × 10)      → financial severity
#   + (ABC Weight × 20)             → strategic importance
#   + (Overstock Penalty × 10)      → working capital drain
#
# Max possible: 40 + 10 + 20 + 10 = 80 (normalised to 0-100 by /80 × 100)

abc_weights = {"A": 1.0, "B": 0.6, "C": 0.3}
analysis["abc_weight"] = analysis["abc_manual_label"].map(abc_weights).fillna(0.3)

analysis["priority_score"] = (
    (analysis["stockout_rate"] * 40)
    + (analysis["annual_gp_at_risk"] / 1000 * 10).clip(upper=10)
    + (analysis["abc_weight"] * 20)
    + (analysis["is_overstocked"].astype(int) * 10)
).round(1)

analysis["priority_score_norm"] = (
    analysis["priority_score"] / 80 * 100
).clip(upper=100).round(1)

# Priority label from score
analysis["priority_label"] = pd.cut(
    analysis["priority_score_norm"],
    bins=[0, 30, 55, 100],
    labels=["LOW", "MEDIUM", "HIGH"]
)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11: SUMMARY FINANCIALS
# ─────────────────────────────────────────────────────────────────────────────
total_gp_at_risk       = analysis["annual_gp_at_risk"].sum()
stockout_skus_gp       = analysis[analysis["stockout_rate"] >= 0.20]["annual_gp_at_risk"].sum()
total_overstock_value  = overstock_df["avg_inv_value"].sum()
capital_reduction_opp  = overstock_df["capital_reduction_opportunity"].sum()
holding_cost_saved     = overstock_df["holding_cost_saved"].sum()
total_ss_investment    = analysis[analysis["stockout_rate"] >= 0.20]["ss_investment_required"].sum()
net_opportunity        = capital_reduction_opp - total_ss_investment

print("\n" + "=" * 65)
print("  FINANCIAL IMPACT SUMMARY")
print("  (Simulated data — stated assumptions apply)")
print("=" * 65)
print(f"\n  STOCKOUT COST (Annual GP at Risk)")
print(f"  Total across all SKUs    : ${total_gp_at_risk:>10,.0f}")
print(f"  Critical stockout SKUs   : ${stockout_skus_gp:>10,.0f}  (SKUs with >=20% stockout rate)")
print(f"\n  OVERSTOCK (Working Capital)")
print(f"  Capital tied up          : ${total_overstock_value:>10,.0f}  (avg inventory value of 4 SKUs)")
print(f"  Conservative 40% target  : ${capital_reduction_opp:>10,.0f}  reduction opportunity")
print(f"  Annual holding cost saved: ${holding_cost_saved:>10,.0f}  at {HOLDING_COST_RATE*100:.0f}% holding rate")
print(f"\n  COST TO FIX")
print(f"  Safety stock investment  : ${total_ss_investment:>10,.0f}  one-time increase in SS")
print(f"\n  NET OPPORTUNITY")
print(f"  Capital freed - SS cost  : ${net_opportunity:>10,.0f}  working capital improvement")
print(f"\n  ASSUMPTIONS BEHIND THESE NUMBERS:")
print(f"  - Stockout cost: lost sales (demand not back-ordered)")
print(f"  - Holding cost rate: {HOLDING_COST_RATE*100:.0f}% of inventory value per year")
print(f"  - Overstock reduction: conservative 40% of average inventory value")
print(f"  - Safety stock Z = 1.65 (95% service level)")

# Per-SKU breakdown
print("\n  GROSS PROFIT AT RISK BY SKU (Critical Stockout SKUs):")
stockout_view = analysis[analysis["stockout_rate"] >= 0.20].sort_values(
    "annual_gp_at_risk", ascending=False
)[["sku_id","product_name","stockout_rate","gross_margin_pct","annual_gp_at_risk","priority_score_norm"]]
stockout_view["stockout_rate_pct"] = (stockout_view["stockout_rate"]*100).round(1)
print(stockout_view[["sku_id","product_name","stockout_rate_pct",
                      "gross_margin_pct","annual_gp_at_risk","priority_score_norm"]].to_string(index=False))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 12: SUPPLIER ROOT CAUSE — STOCKOUT DURATION ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
print("\n[Supplier Root Cause — Stockout Duration Analysis]")
print("How many consecutive stockout months do problem SKUs experience?")

inventory_sorted = inventory.sort_values(["sku_id","snapshot_date"])

def max_consecutive_stockouts(group):
    """Find the maximum run of consecutive zero-inventory months."""
    stockout_flags = (group["units_on_hand"] == 0).astype(int)
    max_run = 0
    current_run = 0
    for v in stockout_flags:
        if v == 1:
            current_run += 1
            max_run = max(max_run, current_run)
        else:
            current_run = 0
    return max_run

consec = (
    inventory_sorted.groupby("sku_id")
    .apply(max_consecutive_stockouts)
    .reset_index()
    .rename(columns={0: "max_consecutive_stockout_months"})
)

analysis = analysis.merge(consec, on="sku_id")

print(analysis[analysis["stockout_rate"] >= 0.10].sort_values(
    "max_consecutive_stockout_months", ascending=False
)[["sku_id","product_name","stockout_rate","max_consecutive_stockout_months",
   "avg_lt","on_time_rate","annual_gp_at_risk"]].to_string(index=False))

print("\n  KEY INSIGHT: A SKU supplied by DeltaSource (24-day LT, 57% delays)")
print("  can experience 3+ consecutive months of stockout after a single late delivery.")
print("  During those months, ALL demand is lost — compounding the GP-at-risk figure.")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 13: EXPORT
# ─────────────────────────────────────────────────────────────────────────────
analysis.to_csv(os.path.join(DATA_DIR, "analysis_financial_impact.csv"), index=False)
overstock_df.to_csv(os.path.join(DATA_DIR, "analysis_overstock_opportunity.csv"), index=False)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 14: VISUALIZATIONS
# ─────────────────────────────────────────────────────────────────────────────

# FIG 11: Financial Impact — GP at Risk vs Working Capital Trapped
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Left: GP at Risk by SKU
gp_plot = analysis[analysis["annual_gp_at_risk"] > 0].sort_values(
    "annual_gp_at_risk", ascending=True
)
bar_colors = [
    PALETTE["red"] if r >= 0.20 else PALETTE["amber"] if r >= 0.10 else PALETTE["teal"]
    for r in gp_plot["stockout_rate"]
]
axes[0].barh(gp_plot["product_name"], gp_plot["annual_gp_at_risk"],
             color=bar_colors, alpha=0.87, height=0.6)
axes[0].set_xlabel("Estimated Annual Gross Profit at Risk ($)", fontsize=9)
axes[0].set_title("Gross Profit at Risk from Stockouts\n(by SKU, annual estimate)",
                  fontsize=11, fontweight="bold")
axes[0].set_facecolor(PALETTE["light"])
axes[0].grid(axis="x", linestyle="--", alpha=0.4)
# Add $ labels
for bar, val in zip(axes[0].patches, gp_plot["annual_gp_at_risk"]):
    if val > 0:
        axes[0].text(val + 200, bar.get_y() + bar.get_height()/2,
                     f"${val:,.0f}", va="center", fontsize=7.5, color="#333")

patches_leg = [
    mpatches.Patch(color=PALETTE["red"],   label="Critical (>=20% stockout)"),
    mpatches.Patch(color=PALETTE["amber"], label="At Risk (10-20%)"),
    mpatches.Patch(color=PALETTE["teal"],  label="Low risk (<10%)"),
]
axes[0].legend(handles=patches_leg, fontsize=8, loc="lower right")

# Right: Working Capital Composition (stacked: healthy vs overstocked)
categories = ["Healthy SKUs", "Overstocked SKUs"]
healthy_cap = analysis[~analysis["is_overstocked"]]["avg_inv_value"].sum()
over_cap    = analysis[analysis["is_overstocked"]]["avg_inv_value"].sum()
over_reduce = overstock_df["capital_reduction_opportunity"].sum()
over_remain = over_cap - over_reduce

axes[1].bar(["Current Working Capital"],
            [healthy_cap], color=PALETTE["teal"], alpha=0.85, label="Healthy SKUs")
axes[1].bar(["Current Working Capital"],
            [over_remain], bottom=[healthy_cap], color=PALETTE["amber"],
            alpha=0.85, label="Overstocked (retained)")
axes[1].bar(["Current Working Capital"],
            [over_reduce], bottom=[healthy_cap + over_remain], color=PALETTE["red"],
            alpha=0.85, label=f"Capital Freed Opp. (${over_reduce:,.0f})")
axes[1].bar(["After Optimization"],
            [healthy_cap + over_remain], color=PALETTE["teal"], alpha=0.85,
            label="_nolegend_")
axes[1].bar(["After Optimization"],
            [over_remain], bottom=[healthy_cap], color=PALETTE["amber"],
            alpha=0.85, label="_nolegend_")

axes[1].set_ylabel("Average Inventory Value ($)", fontsize=9)
axes[1].set_title("Working Capital: Current vs Opportunity\n(Conservative 40% overstock reduction)",
                  fontsize=11, fontweight="bold")
axes[1].legend(fontsize=8, loc="upper right")
axes[1].set_facecolor(PALETTE["light"])
axes[1].grid(axis="y", linestyle="--", alpha=0.4)

plt.suptitle("Financial Impact Analysis — Meridian Retail Group | Simulated Data",
             fontsize=12, fontweight="bold", y=1.01)
plt.tight_layout()
plt.savefig(os.path.join(IMG_DIR, "11_financial_impact.png"), dpi=130, bbox_inches="tight")
plt.close()
print("\n[OK] Saved: 11_financial_impact.png")


# FIG 12: Priority Score Matrix
fig, ax = plt.subplots(figsize=(11, 8))

priority_colors = {
    "HIGH": PALETTE["red"], "MEDIUM": PALETTE["amber"], "LOW": PALETTE["teal"]
}
pcolors = [priority_colors.get(str(p), PALETTE["grey"]) for p in analysis["priority_label"]]
sizes   = (analysis["avg_inv_value"] / 500).clip(lower=50, upper=500)

scatter = ax.scatter(
    analysis["avg_daily_demand"],
    analysis["annual_gp_at_risk"],
    c=pcolors,
    s=sizes,
    alpha=0.82,
    edgecolors="white",
    linewidths=0.8,
    zorder=3
)

# Label all problem SKUs
for _, row in analysis[analysis["priority_score_norm"] >= 40].iterrows():
    ax.annotate(
        f"{row['sku_id']}\n{row['product_name'].split(' ')[0]}",
        xy=(row["avg_daily_demand"], row["annual_gp_at_risk"]),
        fontsize=7.5,
        color=PALETTE["blue"],
        xytext=(8, 4),
        textcoords="offset points"
    )

ax.axhline(5000, color=PALETTE["amber"], linestyle="--", linewidth=1,
           label="GP threshold ($5k/yr)", alpha=0.7)
ax.set_xlabel("Average Daily Demand (units)", fontsize=10)
ax.set_ylabel("Estimated Annual Gross Profit at Risk ($)", fontsize=10)
ax.set_title(
    "SKU Priority Matrix: Daily Demand vs GP at Risk\n"
    "Bubble Size = Avg Inventory Value  |  Color = Priority Level\n"
    "Meridian Retail Group — Simulated Data",
    fontsize=11, fontweight="bold", pad=12
)

legend_patches = [
    mpatches.Patch(color=PALETTE["red"],   label="HIGH Priority"),
    mpatches.Patch(color=PALETTE["amber"], label="MEDIUM Priority"),
    mpatches.Patch(color=PALETTE["teal"],  label="LOW Priority"),
]
ax.legend(handles=legend_patches, fontsize=9, loc="upper right")
ax.set_facecolor(PALETTE["light"])
ax.grid(linestyle="--", alpha=0.3, zorder=1)
plt.tight_layout()
plt.savefig(os.path.join(IMG_DIR, "12_priority_score_matrix.png"), dpi=130, bbox_inches="tight")
plt.close()
print("[OK] Saved: 12_priority_score_matrix.png")


# FIG 13: Root Cause Chain — DeltaSource Impact
fig, ax = plt.subplots(figsize=(12, 5))

# Show monthly stockout pattern for DeltaSource SKUs
delta_skus = ["SKU009", "SKU014"]
inventory["year_month"] = inventory["snapshot_date"].dt.to_period("M")
delta_inv = inventory[inventory["sku_id"].isin(delta_skus)].copy()
delta_inv = delta_inv.merge(products[["sku_id","product_name"]], on="sku_id")

monthly_stockout = (
    delta_inv.groupby(["year_month","product_name"])
    .agg(avg_stock=("units_on_hand","mean"))
    .reset_index()
    .sort_values("year_month")
)

colors_line = {
    "External SSD 1TB":    PALETTE["red"],
    "Mechanical Keyboard": PALETTE["blue"],
}
for pname, grp in monthly_stockout.groupby("product_name"):
    x = [str(p) for p in grp["year_month"]]
    ax.plot(x, grp["avg_stock"], marker="o", markersize=4,
            linewidth=1.8, color=colors_line.get(pname, PALETTE["grey"]),
            label=pname)
    # Shade stockout zones
    for i, (xi, yi) in enumerate(zip(x, grp["avg_stock"])):
        if yi < 5:
            ax.axvspan(i - 0.4, i + 0.4, alpha=0.15, color=PALETTE["red"])

ax.axhline(0, color="#ccc", linewidth=0.8)
ax.set_title(
    "DeltaSource-Supplied SKUs: Avg Monthly Inventory On Hand\n"
    "Red shading = near-zero / stockout months  |  Meridian Retail Group | Simulated Data",
    fontsize=11, fontweight="bold", pad=12
)
ax.set_ylabel("Avg Units On Hand", fontsize=9)
ax.set_xlabel("Month", fontsize=9)
ax.legend(fontsize=9)
plt.xticks(rotation=45, ha="right", fontsize=7.5)
ax.set_facecolor(PALETTE["light"])
ax.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()
plt.savefig(os.path.join(IMG_DIR, "13_deltasource_stockout_pattern.png"),
            dpi=130, bbox_inches="tight")
plt.close()
print("[OK] Saved: 13_deltasource_stockout_pattern.png")

print("\n[DONE] Financial impact analysis complete.")
print(f"  3 new charts saved to /images")
print(f"  2 new CSVs saved to /data")
print(f"\n  HEADLINE NUMBERS FOR RESUME / INTERVIEW:")
print(f"  Estimated annual GP at risk (critical SKUs): ${stockout_skus_gp:,.0f}")
print(f"  Working capital reduction opportunity      : ${capital_reduction_opp:,.0f}")
print(f"  Annual holding cost savings possible       : ${holding_cost_saved:,.0f}")
print(f"  Net working capital opportunity            : ${net_opportunity:,.0f}")
print(f"\n  NOTE: These are model estimates from synthetic data.")
print(f"  Actual impact requires real demand, margin, and holding cost data.")
