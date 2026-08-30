# Executive Summary
## Supply Chain Performance Review — Meridian Retail Group
### Period: January 2023 – December 2024 | Prepared by: Analytics Team
#### ⚠️ Simulated Data — Educational Portfolio Project | All figures from synthetic dataset

---

## BOTTOM LINE

Meridian Retail Group has a **two-sided inventory problem** costing an estimated **$428,000 in annual gross profit at risk** from stockouts, while simultaneously holding **$133,000 in excess working capital** in overstocked products. Both problems are fixable within 90 days without capital investment — they require policy changes, not budget.

The core operational failure: **the company has no formal reorder point policy.** Replenishment is reactive. When a supplier is late or demand spikes, inventory runs out. When demand is weak, stock accumulates. Neither outcome is monitored proactively.

---

## THREE THINGS MANAGEMENT NEEDS TO KNOW

**1. Four products are losing revenue every month because of preventable stockouts.**

SKU001 (Bluetooth Headphones Pro), SKU008 (Webcam HD 1080p), SKU009 (External SSD 1TB), and SKU014 (Mechanical Keyboard) collectively run out of stock in **70–83% of months** at one or more warehouse locations. These are all Class A products — they represent the highest revenue concentration in the portfolio. Estimated gross profit at risk from stockout-related lost sales: **~$428,000 annually** (based on avg daily demand × stockout rate × 365 days × gross margin per unit; assumes lost sales, not back-orders).

**2. One supplier is the single biggest operational risk.**

DeltaSource International supplies both SKU009 and SKU014. Its average lead time is **24 days** — nearly 4 weeks — and it delivers on time only **42.6%** of the time. When DeltaSource is late, SKU014 has been observed in consecutive stockout for **5 straight months**. This is not a demand forecasting problem. It is a supplier dependency problem with a known solution: qualify a second source.

**3. $133,000 in working capital is sitting in products that barely move.**

Four products — Monitor Stand Adjustable, Desk Lamp LED, Cable Management Box, and Desk Organizer Set — have annual inventory turnover below 2.8× (industry healthy range: 4–8×). Their combined average inventory value is **$333,000**. A conservative 40% reduction in order quantities over 90 days would free approximately $133,000 in cash and save **~$27,000 per year** in holding costs (at 20% annual holding cost rate).

---

## ROOT CAUSE SUMMARY

| Problem | Mechanism | Evidence |
|---------|-----------|---------|
| SKU001 stockouts | Q4 demand spikes 35–40% above baseline. No seasonal safety stock buffer. | Monthly demand index Nov–Dec = 1.25–1.40. Stockout rate 71% across all months. |
| SKU009 / SKU014 stockouts | DeltaSource: 24-day lead time + 57% late deliveries = inventory depletes before replenishment arrives | Max consecutive stockout months: SKU014 = 5, SKU009 = 3. Both co-supplied by DeltaSource. |
| SKU008 stockouts | High demand variability (CV=0.35) + reorder point not calibrated for variability | Demand spikes (>2× daily avg) observed on ~5% of days. ROP set too low to absorb variance. |
| Overstock SKUs | Purchase quantities set above actual demand. No turnover review triggers purchasing pause. | Annual turnover 1.4–2.8× on 4 SKUs vs 4–8× healthy target. Avg inventory $333k total. |

---

## FINANCIAL SUMMARY

*(Simulated data. Assumptions stated below.)*

| Opportunity | Annual Estimate | Assumption |
|-------------|----------------|------------|
| GP at risk from stockouts (4 critical SKUs) | **~$428,000** | Lost sale (not back-ordered); avg daily demand × stockout rate × 365 × gross margin per unit |
| Working capital freed from overstock reduction | **~$133,000** | Conservative 40% reduction in avg inventory of 4 overstocked SKUs over 90 days |
| Annual holding cost savings from overstock reduction | **~$27,000** | 20% annual holding cost rate on freed capital — standard industry assumption |
| Safety stock investment to fix stockout SKUs | **~$3,000–$8,000** | Incremental SS units × unit cost, at Z=1.65 (95% service level) |
| **Net working capital improvement (year 1)** | **~$125,000+** | Capital freed − SS investment + holding cost savings (directional estimate only) |

---

## WHAT TO DO: DECISION FRAMEWORK

Management needs to make **three concrete decisions** in the next 30 days:

### Decision 1 — Set formal reorder points for all 20 SKUs (Week 1)

Use the calculated reorder points from this analysis:
```
Reorder Point = (Avg Daily Demand × Lead Time) + Safety Stock
Safety Stock  = 1.65 × Daily Demand Std Dev × √Lead Time
```
Focus immediately on SKU001, SKU008, SKU009, SKU014 — which are all below their calculated reorder points today.

**Why this can't wait:** Every month these SKUs stock out, the company loses ~$35,000 in gross profit. This is a $35k/month problem with a spreadsheet solution.

### Decision 2 — Act on DeltaSource before the next purchase cycle (Week 2)

Two options, in order of preference:
- **Option A:** Issue an immediate performance improvement plan to DeltaSource with a 60-day deadline and measurable OTD targets. Begin qualifying a second supplier in parallel.
- **Option B:** Place a larger buffer order from DeltaSource now to cover 2–3 months of demand while alternative supplier qualification is completed.

Do not wait for the annual supplier review. The 5-month consecutive stockout on SKU014 means this has already caused significant customer-facing impact.

### Decision 3 — Pause purchasing on overstocked SKUs (Week 1)

Immediate purchase freeze on SKU005, SKU010, SKU013, SKU017. Current inventory covers multiple months of demand. Redirecting this working capital partially funds the safety stock increase for stockout SKUs — making the net cost of the fix close to zero.

---

## RECOMMENDED 90-DAY ROADMAP

| Weeks | Action | Owner | Expected Outcome |
|-------|--------|-------|-----------------|
| 1–2 | Implement ROP + SS for Class A stockout SKUs | Procurement | Reorder triggered for 2–4 SKUs immediately |
| 1–2 | Freeze purchasing for 4 overstocked SKUs | Procurement | Working capital stops accumulating |
| 2–4 | Formal DeltaSource performance review | Supply Chain | OTD target set; 60-day improvement clock starts |
| 4–8 | Begin qualifying backup supplier for SKU009, SKU014 | Supply Chain | Second source by end of quarter |
| 6–10 | Implement October Q4 seasonal SS buffer (+30% for Class A) | Planning | Reduce Q4 holiday stockout risk |
| 10–13 | Evaluate SKU013, SKU017 for product rationalization | Category Mgmt | Potential portfolio simplification |
| 13 | Monthly inventory review with ROP tracking dashboard | Analytics | Ongoing, sustainable policy |

---

*This analysis is based on 24 months of synthetically generated data for Meridian Retail Group, a fictional company created for educational portfolio purposes. Financial estimates are directional and based on the stated assumptions. They should not be treated as audited projections. Real implementation requires actual POS data, confirmed margin rates, and operational holding cost data.*
