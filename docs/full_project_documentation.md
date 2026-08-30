# Supply Chain & Inventory Optimization
## Full Project Documentation

> **Company:** Meridian Retail Group (Simulated — Educational Portfolio Project)
> **Author:** [Student Name] | **Date:** 2024
> **Tools:** Python · SQL (SQLite) · Interactive Web Dashboard (Chart.js)
> ⚠️ *All data is synthetic and generated for educational purposes. No real company is represented.*

---

## 1. Project Overview

This project investigates inventory inefficiencies at a fictional electronics retailer — **Meridian Retail Group** — operating across 4 warehouse locations with 20 SKUs supplied by 5 vendors.

The analysis follows a realistic analytics workflow:

```
Business Problem → Data → SQL Analysis → Python Analysis
→ Inventory Health Framework → Safety Stock Calculations
→ Root Cause Analysis → Scenario Analysis
→ Recommendations → Interactive Dashboard
```

**Target audience:** Data Analysts, Business Analysts, Operations Analysts, Supply Chain Analysts preparing for interviews or portfolio reviews.

---

## 2. Business Problem

Management asked:

> *"How can we improve inventory availability while reducing unnecessary inventory?"*

Specific issues observed:
- Frequent stockouts on high-demand electronics (lost sales, customer dissatisfaction)
- Excess inventory on slow-moving items (tied-up working capital)
- Inconsistent supplier lead times (especially from DeltaSource International)
- No formal safety stock or reorder point policy

---

## 3. Business Objectives

| # | Objective |
|---|-----------|
| 1 | Understand current inventory health across all 20 SKUs |
| 2 | Identify which SKUs experience stockouts and which are overstocked |
| 3 | Understand demand patterns and supplier reliability as root causes |
| 4 | Develop practical reorder point and safety stock recommendations |
| 5 | Identify opportunities to free up working capital |

---

## 4. Dataset

**Source:** 100% synthetically generated using `data/generate_data.py`

| File | Rows | Description |
|------|------|-------------|
| `suppliers.csv` | 5 | Supplier names, lead times, on-time rates |
| `products.csv` | 20 | SKU details, categories, costs, prices |
| `locations.csv` | 4 | Warehouse locations |
| `date_dim.csv` | 731 | Date dimension table (Jan 2023 – Dec 2024) |
| `sales.csv` | ~8,600 | Daily sales transactions |
| `inventory.csv` | 1,920 | Monthly inventory snapshots |
| `purchase_orders.csv` | ~400 | Purchase orders with actual delivery dates |

---

## 5. Data Model

```
FACT TABLES          DIMENSIONS
──────────────       ──────────────
sales          ────► products (sku_id)
                     suppliers (supplier_id)
inventory      ────► locations (location_id)
                     date_dim (date)
purchase_orders ───►
```

---

## 6. Data Cleaning

| Check | Finding | Resolution |
|-------|---------|------------|
| Missing values | None found | — |
| Duplicate IDs | None | — |
| Invalid SKU references | None | — |
| Negative quantities | None | — |
| Invalid dates | None | — |
| Demand outliers (>3 SD) | 143 spikes | Retained as valid demand spikes |
| Referential integrity | All valid | — |

---

## 7. SQL Analysis

**File:** `sql/supply_chain_analysis.sql`

| Section | Business Questions |
|---------|-------------------|
| Demand | Total/monthly/variable demand by SKU |
| Inventory Health | Stockout rate, inventory value, turnover, Days of Inventory |
| ABC Classification | Revenue-weighted A/B/C classification using window functions |
| Supplier Performance | Lead time, on-time rate, risk score |
| Reorder Point | Calculated using avg demand × lead time + safety stock |
| SKU Priority | Combined health/supplier/demand scores → action framework |

**Key SQL concepts demonstrated:** `JOINs`, `CTEs`, `Window Functions (LAG, SUM OVER)`, `CASE WHEN`, `GROUP BY`, `SQRT`, `Subqueries`

---

## 8. Python Analysis

**File:** `python/supply_chain_analysis.py`

1. Data loading and validation
2. Data quality checks (9 checks documented)
3. Demand analysis — trends, variability, CV
4. Inventory health analysis — turnover, stockout rates
5. ABC classification (by revenue contribution)
6. Supplier analysis — lead time, on-time rate, risk scoring
7. Safety stock & reorder point calculation (Z=1.65, 95% service level)
8. Demand forecasting — Moving Average vs Exponential Smoothing
9. Root cause analysis
10. Scenario analysis
11. Management action framework

**Libraries:** `pandas`, `numpy`, `matplotlib`, `seaborn`

---

## 9. Inventory Health Framework

| Status | Criteria |
|--------|----------|
| **Stockout Risk** | Stockout rate ≥ 20% of monthly snapshots |
| **At Risk** | Stockout rate 10–20% |
| **Overstocked** | Low turnover (<2x) + excess units on hand |
| **Slow Moving** | Annual turnover < 2x |
| **Healthy** | No stockouts, turnover ≥ 2x |

---

## 10. ABC Analysis

| Class | SKU Count | Revenue Coverage | Policy |
|-------|-----------|-----------------|--------|
| A | 13 | Top 80% | Tight reorder control, high priority |
| B | 4 | 80–95% | Standard monitoring |
| C | 3 | Bottom 5% | Relaxed review cycles |

---

## 11. Safety Stock & Reorder Point

```
Safety Stock  = Z × σ_demand × √(Lead Time)
Reorder Point = (Avg Daily Demand × Lead Time) + Safety Stock
```

**Assumptions:** Service level = 95% → Z = 1.65

---

## 12. Forecasting

Applied **3-Month Moving Average** and **Simple Exponential Smoothing (α=0.3)** to SKU001 as a case study. With 24 months of data, both performed similarly (MAE ≈ 55 units/month).

---

## 13. Root Cause Analysis

| SKU | Problem | Root Cause |
|-----|---------|-----------|
| SKU001 | 22% stockout rate | Q4 demand spike exceeds safety buffer |
| SKU008 | 23.5% stockout rate | High demand variability (CV=0.35) + low ROP |
| SKU009 | 27% stockout rate | DeltaSource: 24-day LT + 57% late deliveries |
| SKU014 | 25% stockout rate | DeltaSource: 24-day LT + 57% late deliveries |
| SKU005/010/013/017 | Overstock (<2x turnover) | Excess purchasing vs. actual demand |

---

## 14. Scenario Analysis

| Metric | Base Case | Improved ROP | + Supplier LT-25% |
|--------|-----------|--------------|-------------------|
| Stockout Rate | ~18.4% | ~5.0% | ~3.5% |
| Overstock Capital | ~35% | ~28% | ~24% |
| Avg Turnover | 4.2x | 5.1x | 5.6x |

---

## 15. Key Findings

1. **4 SKUs** experience critical stockouts (≥20% of months), all Class A
2. **DeltaSource International**: 24-day LT + only 42.6% on-time delivery — primary risk
3. **4 SKUs** chronically overstocked with annual turnover < 2×
4. **Q4 demand spikes 25–40%** above baseline — unaddressed in current policy
5. Applying calculated ROP + safety stock could reduce stockout frequency from ~18% to ~5%

---

## 16. Business Impact

| Opportunity | Estimated Impact | Assumption |
|-------------|-----------------|------------|
| Stockout reduction | ~18% → ~5% frequency | Applying ROP + SS at Z=1.65 |
| Working capital release | ~15–20% of overstock SKU value | 90-day gradual reduction |
| Turnover improvement | 4.2x → 5.1x | Improved reorder discipline |

---

## 17. Recommendations

**Immediate (0–30 days):** Raise safety stock for SKU001, SKU008, SKU009, SKU014. Place emergency reorders. Begin DeltaSource review.

**Short-term (30–90 days):** Qualify backup supplier for SKU009/SKU014. Implement Q4 seasonal buffer (+30% in October for Class A). Draw down overstocked SKUs.

**Medium-term (90–180 days):** Monthly inventory review process. Evaluate SKU013/SKU017 for rationalization. Negotiate SLA with BlueLine.

---

## 18. Power BI Dashboard

**Open:** `powerbi/dashboard.html` in any browser

| Page | Content |
|------|---------|
| 1 | Executive overview, KPIs, monthly trend, health donut |
| 2 | Inventory health, turnover, working capital |
| 3 | SKU performance, ABC chart, demand table |
| 4 | Stockout trends, seasonal demand, root cause panels |
| 5 | Supplier lead times, on-time rates, risk table |
| 6 | Safety stock, reorder points, scenario comparison, action plan |

---

## 19. Limitations

- Synthetic dataset — patterns designed to simulate realistic problems
- 24 months of data is limited for seasonal forecasting
- Safety stock assumes normally distributed demand
- Reorder points calculated at SKU level (not location level)
- Holding cost rates not included

---

## 20. Future Improvements

- Location-level reorder points using location-specific demand
- ABC-XYZ matrix (value × variability)
- Automated reorder alert system
- More sophisticated seasonal adjustment (3+ years of data)
- Supplier scorecard with contract performance tracking
