-- ====================================================================
-- SUPPLEMENTAL SQL ANALYSIS — Financial Impact & Data Quality
-- Supply Chain & Inventory Optimization
-- Company: Meridian Retail Group (Simulated / Educational)
-- ====================================================================
-- This script adds:
--   1. Data Quality checks with business-context explanations
--   2. Financial impact queries (GP at risk, working capital trapped)
--   3. Supplier root cause query (consecutive stockout months)
--   4. Priority scoring formula (documented and reproducible)
-- ====================================================================


-- ====================================================================
-- PART A: DATA QUALITY AUDIT
-- Purpose: Validate data integrity before analysis.
--          These are the checks any analyst should run on a new dataset.
-- ====================================================================

-- A.1 Row counts and coverage check
-- Business question: Is the data complete for the analysis period?
SELECT
    'sales'           AS table_name,
    COUNT(*)          AS total_rows,
    MIN(date)         AS earliest_date,
    MAX(date)         AS latest_date,
    COUNT(DISTINCT sku_id)      AS distinct_skus,
    COUNT(DISTINCT location_id) AS distinct_locations
FROM sales
UNION ALL
SELECT
    'inventory',
    COUNT(*),
    MIN(snapshot_date),
    MAX(snapshot_date),
    COUNT(DISTINCT sku_id),
    COUNT(DISTINCT location_id)
FROM inventory
UNION ALL
SELECT
    'purchase_orders',
    COUNT(*),
    MIN(order_date),
    MAX(actual_delivery_date),
    COUNT(DISTINCT sku_id),
    COUNT(DISTINCT supplier_id)
FROM purchase_orders;


-- A.2 Referential integrity — SKUs in sales that don't exist in products
-- Finding: Should return 0. If > 0, orphaned sales records need investigation.
SELECT
    'Orphaned sale SKUs'    AS check_name,
    COUNT(DISTINCT sku_id)  AS count_issues
FROM sales
WHERE sku_id NOT IN (SELECT sku_id FROM products)
UNION ALL
SELECT
    'Orphaned inventory SKUs',
    COUNT(DISTINCT sku_id)
FROM inventory
WHERE sku_id NOT IN (SELECT sku_id FROM products)
UNION ALL
SELECT
    'Orphaned PO supplier IDs',
    COUNT(DISTINCT supplier_id)
FROM purchase_orders
WHERE supplier_id NOT IN (SELECT supplier_id FROM suppliers);


-- A.3 Negative quantity check
-- Business logic: units_sold and units_on_hand should never be negative.
-- Negative values indicate data entry errors or returns not modeled separately.
SELECT
    'Negative units_sold in sales'          AS check_name,
    COUNT(*) AS count_issues
FROM sales WHERE units_sold < 0
UNION ALL
SELECT
    'Negative units_on_hand in inventory',
    COUNT(*)
FROM inventory WHERE units_on_hand < 0
UNION ALL
SELECT
    'Delivery before order date in POs',
    COUNT(*)
FROM purchase_orders
WHERE actual_delivery_date < order_date;


-- A.4 Demand outlier detection
-- Business purpose: Extreme demand spikes can distort safety stock calculations.
-- Flag records > 3 standard deviations from SKU mean.
-- Action: Retain for analysis (these are real demand spikes), but document them.
WITH sku_stats AS (
    SELECT
        sku_id,
        AVG(CAST(units_sold AS FLOAT)) AS mean_units,
        -- SQLite approx std dev
        SQRT(
            SUM((units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT))
                               FROM sales s2 WHERE s2.sku_id = s1.sku_id))
                * (units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT))
                                 FROM sales s2 WHERE s2.sku_id = s1.sku_id)))
            / COUNT(*)
        ) AS std_units
    FROM sales s1
    GROUP BY sku_id
)
SELECT
    s.sku_id,
    p.product_name,
    COUNT(*) AS outlier_transactions,
    MAX(s.units_sold) AS max_spike,
    ROUND(ss.mean_units, 1) AS mean_daily,
    ROUND(ss.std_units, 1) AS std_daily
FROM sales s
JOIN sku_stats ss ON s.sku_id = ss.sku_id
JOIN products p ON s.sku_id = p.sku_id
WHERE s.units_sold > ss.mean_units + 3 * ss.std_units
GROUP BY s.sku_id, p.product_name, ss.mean_units, ss.std_units
ORDER BY outlier_transactions DESC;

-- Interpretation: Demand spikes are real events (promotions, bulk orders, viral trends).
-- They should be RETAINED in the data (not removed) but NOTED when calculating safety stock.
-- Safety stock formula (Z × σ × √LT) already accounts for variability including spikes.


-- A.5 Inventory snapshot completeness check
-- Business purpose: Every SKU × Location × Month combination should exist.
-- Missing snapshots indicate data pipeline gaps.
WITH expected AS (
    SELECT p.sku_id, l.location_id
    FROM products p CROSS JOIN locations l
),
snapshot_months AS (
    SELECT DISTINCT strftime('%Y-%m', snapshot_date) AS yr_mo FROM inventory
),
expected_full AS (
    SELECT e.sku_id, e.location_id, s.yr_mo
    FROM expected e CROSS JOIN snapshot_months s
),
actual AS (
    SELECT sku_id, location_id, strftime('%Y-%m', snapshot_date) AS yr_mo
    FROM inventory
)
SELECT
    'Missing inventory snapshots' AS check_name,
    COUNT(*) AS count_issues
FROM expected_full ef
WHERE NOT EXISTS (
    SELECT 1 FROM actual a
    WHERE a.sku_id = ef.sku_id
      AND a.location_id = ef.location_id
      AND a.yr_mo = ef.yr_mo
);


-- ====================================================================
-- PART B: FINANCIAL IMPACT QUERIES
-- Purpose: Quantify the business consequence of inventory problems.
--          This is what converts an analytics project into a consulting deliverable.
-- ====================================================================

-- B.1 Estimated Annual Gross Profit at Risk from Stockouts
-- Formula:
--   GP at Risk = avg_daily_demand × stockout_rate × 365 × (unit_price - unit_cost)
-- Assumption: Demand is LOST during stockout (not back-ordered).
--             Appropriate for consumer electronics where substitutes are readily available.
WITH daily_demand AS (
    SELECT
        sku_id,
        AVG(CAST(units_sold AS FLOAT)) AS avg_daily_demand
    FROM sales
    GROUP BY sku_id
),
stockout_by_location_month AS (
    -- A month has a stockout if ANY location runs out of stock
    SELECT
        sku_id,
        snapshot_date,
        MIN(units_on_hand) AS min_stock_any_location  -- 0 = stockout at that location
    FROM inventory
    GROUP BY sku_id, snapshot_date
),
stockout_rate AS (
    SELECT
        sku_id,
        COUNT(*) AS total_months,
        SUM(CASE WHEN min_stock_any_location = 0 THEN 1 ELSE 0 END) AS stockout_months,
        ROUND(100.0 * SUM(CASE WHEN min_stock_any_location = 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS stockout_rate_pct
    FROM stockout_by_location_month
    GROUP BY sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    p.abc_manual_label                                        AS abc_class,
    ROUND(d.avg_daily_demand, 1)                             AS avg_daily_demand,
    ROUND(p.unit_price - p.unit_cost, 2)                     AS gross_margin_per_unit,
    ROUND((p.unit_price - p.unit_cost) / p.unit_price * 100, 1) AS gross_margin_pct,
    sr.stockout_rate_pct,
    sr.stockout_months,
    -- Annual GP at Risk calculation
    ROUND(
        d.avg_daily_demand
        * (sr.stockout_rate_pct / 100.0)
        * 365
        * (p.unit_price - p.unit_cost),
        0
    )                                                         AS est_annual_gp_at_risk,
    -- Risk tier
    CASE
        WHEN sr.stockout_rate_pct >= 50 THEN 'CRITICAL'
        WHEN sr.stockout_rate_pct >= 20 THEN 'HIGH'
        WHEN sr.stockout_rate_pct >= 10 THEN 'MODERATE'
        ELSE 'LOW'
    END                                                       AS gp_risk_tier
FROM products p
JOIN daily_demand d    ON p.sku_id = d.sku_id
JOIN stockout_rate sr  ON p.sku_id = sr.sku_id
ORDER BY est_annual_gp_at_risk DESC;


-- B.2 Working Capital Trapped in Overstocked SKUs
-- Business question: Which SKUs are tying up cash that could be redeployed?
WITH sku_cogs AS (
    SELECT sku_id, SUM(cogs) / 2.0 AS annual_cogs  -- 2-year total / 2
    FROM sales
    GROUP BY sku_id
),
total_inv AS (
    -- Sum inventory across all locations, then average across months
    SELECT
        sku_id,
        AVG(monthly_total_value) AS avg_total_inv_value
    FROM (
        SELECT sku_id, snapshot_date,
               SUM(inventory_value) AS monthly_total_value
        FROM inventory
        GROUP BY sku_id, snapshot_date
    )
    GROUP BY sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    p.abc_manual_label                                        AS abc_class,
    ROUND(ti.avg_total_inv_value, 0)                         AS avg_inv_value,
    ROUND(c.annual_cogs, 0)                                  AS annual_cogs,
    ROUND(c.annual_cogs / NULLIF(ti.avg_total_inv_value, 0), 2) AS inventory_turnover,
    ROUND(365.0 / NULLIF(c.annual_cogs / NULLIF(ti.avg_total_inv_value, 0), 0), 0) AS days_of_inventory,
    -- Conservative 40% reduction target
    ROUND(ti.avg_total_inv_value * 0.40, 0)                  AS capital_reduction_opportunity,
    -- Annual holding cost at 20% rate
    ROUND(ti.avg_total_inv_value * 0.40 * 0.20, 0)           AS annual_holding_cost_saved,
    CASE
        WHEN c.annual_cogs / NULLIF(ti.avg_total_inv_value, 0) < 2.0 THEN 'OVERSTOCKED (<2x turnover)'
        WHEN c.annual_cogs / NULLIF(ti.avg_total_inv_value, 0) < 4.0 THEN 'MODERATE (2-4x turnover)'
        ELSE 'HEALTHY (>4x turnover)'
    END AS working_capital_status
FROM products p
JOIN sku_cogs c  ON p.sku_id = c.sku_id
JOIN total_inv ti ON p.sku_id = ti.sku_id
ORDER BY inventory_turnover ASC;


-- B.3 Total Financial Opportunity Summary
-- One-row summary for executive reporting
WITH sku_cogs AS (
    SELECT sku_id, SUM(cogs) / 2.0 AS annual_cogs FROM sales GROUP BY sku_id
),
total_inv AS (
    SELECT sku_id, AVG(mv) AS avg_inv_value
    FROM (SELECT sku_id, snapshot_date, SUM(inventory_value) AS mv
          FROM inventory GROUP BY sku_id, snapshot_date)
    GROUP BY sku_id
),
turnover_tbl AS (
    SELECT ti.sku_id,
           ti.avg_inv_value,
           c.annual_cogs / NULLIF(ti.avg_inv_value, 0) AS turnover
    FROM total_inv ti JOIN sku_cogs c ON ti.sku_id = c.sku_id
),
daily_demand AS (
    SELECT sku_id, AVG(CAST(units_sold AS FLOAT)) AS avg_dd FROM sales GROUP BY sku_id
),
stockout_rate AS (
    SELECT sku_id,
           ROUND(100.0 * SUM(CASE WHEN min_s = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS so_rate
    FROM (SELECT sku_id, snapshot_date, MIN(units_on_hand) AS min_s FROM inventory GROUP BY sku_id, snapshot_date)
    GROUP BY sku_id
)
SELECT
    'TOTAL FINANCIAL OPPORTUNITY'                               AS summary,
    ROUND(SUM(
        CASE WHEN sr.so_rate >= 20
             THEN d.avg_dd * (sr.so_rate/100) * 365 * (p.unit_price - p.unit_cost)
             ELSE 0 END), 0)                                    AS est_annual_gp_at_risk,
    ROUND(SUM(
        CASE WHEN tt.turnover < 2.0 THEN tt.avg_inv_value * 0.40 ELSE 0 END), 0)
                                                                AS capital_reduction_opportunity,
    ROUND(SUM(
        CASE WHEN tt.turnover < 2.0 THEN tt.avg_inv_value * 0.40 * 0.20 ELSE 0 END), 0)
                                                                AS annual_holding_cost_saved
FROM products p
JOIN daily_demand d    ON p.sku_id = d.sku_id
JOIN stockout_rate sr  ON p.sku_id = sr.sku_id
JOIN turnover_tbl tt   ON p.sku_id = tt.sku_id;


-- ====================================================================
-- PART C: SUPPLIER ROOT CAUSE — CONSECUTIVE STOCKOUT ANALYSIS
-- Purpose: Prove that DeltaSource's lead time failures create multi-month
--          stockout windows, not just single-month incidents.
--          This elevates the RCA from "supplier is bad" to "here is the
--          specific mechanism causing the stockout."
-- ====================================================================

-- C.1 Max Consecutive Stockout Months by SKU
-- SQLite doesn't have LAG-based gap island syntax as cleanly as other databases,
-- so we use a subquery approach to find consecutive runs.
WITH inventory_flags AS (
    SELECT
        i.sku_id,
        p.product_name,
        p.supplier_id,
        i.snapshot_date,
        -- 1 if any location stocked out this month
        CASE WHEN MIN(i.units_on_hand) = 0 THEN 1 ELSE 0 END AS stockout_flag,
        -- Assign a row number within each SKU ordered by date
        ROW_NUMBER() OVER (PARTITION BY i.sku_id ORDER BY i.snapshot_date) AS rn
    FROM inventory i
    JOIN products p ON i.sku_id = p.sku_id
    GROUP BY i.sku_id, p.product_name, p.supplier_id, i.snapshot_date
),
grouped AS (
    SELECT
        sku_id,
        product_name,
        supplier_id,
        snapshot_date,
        stockout_flag,
        -- Island detection: subtract row number from running sum to group consecutive stockouts
        rn - SUM(stockout_flag) OVER (PARTITION BY sku_id ORDER BY snapshot_date) AS island_key
    FROM inventory_flags
),
run_lengths AS (
    SELECT
        sku_id,
        product_name,
        supplier_id,
        island_key,
        SUM(stockout_flag) AS consecutive_stockout_months
    FROM grouped
    WHERE stockout_flag = 1
    GROUP BY sku_id, product_name, supplier_id, island_key
)
SELECT
    rl.sku_id,
    rl.product_name,
    rl.supplier_id,
    s.supplier_name,
    ROUND(s.avg_lead_time_days, 0)  AS supplier_avg_lead_time,
    ROUND(s.on_time_rate * 100, 1)  AS supplier_on_time_pct,
    MAX(rl.consecutive_stockout_months) AS max_consecutive_stockout_months,
    SUM(rl.consecutive_stockout_months) AS total_stockout_months,
    COUNT(rl.island_key)            AS distinct_stockout_episodes
FROM run_lengths rl
JOIN suppliers s ON rl.supplier_id = s.supplier_id
GROUP BY rl.sku_id, rl.product_name, rl.supplier_id, s.supplier_name,
         s.avg_lead_time_days, s.on_time_rate
ORDER BY max_consecutive_stockout_months DESC;

-- C.2 Supplier-SKU Financial Risk Linkage
-- Connect supplier reliability directly to the financial cost.
-- This answers: "Which supplier relationship is costing us the most money?"
WITH daily_demand AS (
    SELECT sku_id, AVG(CAST(units_sold AS FLOAT)) AS avg_dd
    FROM sales GROUP BY sku_id
),
stockout_rate AS (
    SELECT sku_id,
           SUM(CASE WHEN min_s = 0 THEN 1 ELSE 0 END) * 1.0 / COUNT(*) AS so_rate
    FROM (SELECT sku_id, snapshot_date, MIN(units_on_hand) AS min_s
          FROM inventory GROUP BY sku_id, snapshot_date)
    GROUP BY sku_id
)
SELECT
    p.supplier_id,
    s.supplier_name,
    ROUND(s.avg_lead_time_days, 0)      AS avg_lead_time_days,
    ROUND(s.on_time_rate * 100, 1)      AS on_time_rate_pct,
    COUNT(p.sku_id)                     AS skus_supplied,
    ROUND(SUM(
        d.avg_dd
        * sr.so_rate
        * 365
        * (p.unit_price - p.unit_cost)
    ), 0)                               AS total_gp_at_risk_from_this_supplier,
    CASE
        WHEN s.avg_lead_time_days > 14 AND s.on_time_rate < 0.75 THEN 'ACTION REQUIRED'
        WHEN s.avg_lead_time_days > 10 OR  s.on_time_rate < 0.85 THEN 'MONITOR CLOSELY'
        ELSE 'PERFORMING WELL'
    END                                 AS supplier_action_status
FROM products p
JOIN suppliers s    ON p.supplier_id = s.supplier_id
JOIN daily_demand d ON p.sku_id = d.sku_id
JOIN stockout_rate sr ON p.sku_id = sr.sku_id
GROUP BY p.supplier_id, s.supplier_name, s.avg_lead_time_days, s.on_time_rate
ORDER BY total_gp_at_risk_from_this_supplier DESC;


-- ====================================================================
-- PART D: PRIORITY SCORE — DOCUMENTED FORMULA
-- Purpose: Replace subjective HIGH/MEDIUM/LOW labels with a
--          reproducible, defensible scoring system.
--          Every interviewer will ask: "Why is SKU X higher priority than SKU Y?"
--          This query provides an evidence-based answer.
-- ====================================================================

-- Priority Score Formula (documented):
--   Component 1: Stockout severity     = stockout_rate_pct × 40       (max 40 pts)
--   Component 2: Financial risk        = MIN(gp_at_risk/1000 × 10, 10) (max 10 pts)
--   Component 3: Strategic importance  = ABC weight × 20               (max 20 pts)
--      Class A = 1.0, Class B = 0.6, Class C = 0.3
--   Component 4: Overstock penalty     = 10 if turnover < 2.0          (max 10 pts)
--   Total max = 80, normalized to 100

WITH daily_demand AS (
    SELECT sku_id, AVG(CAST(units_sold AS FLOAT)) AS avg_dd
    FROM sales GROUP BY sku_id
),
stockout_rate AS (
    SELECT sku_id,
           ROUND(SUM(CASE WHEN min_s = 0 THEN 1.0 ELSE 0 END) / COUNT(*) * 100, 1) AS so_pct
    FROM (SELECT sku_id, snapshot_date, MIN(units_on_hand) AS min_s
          FROM inventory GROUP BY sku_id, snapshot_date)
    GROUP BY sku_id
),
sku_cogs AS (
    SELECT sku_id, SUM(cogs) / 2.0 AS annual_cogs FROM sales GROUP BY sku_id
),
total_inv AS (
    SELECT sku_id, AVG(mv) AS avg_inv_value
    FROM (SELECT sku_id, snapshot_date, SUM(inventory_value) AS mv
          FROM inventory GROUP BY sku_id, snapshot_date)
    GROUP BY sku_id
),
gp_risk AS (
    SELECT p.sku_id,
           ROUND(d.avg_dd * (sr.so_pct/100) * 365 * (p.unit_price - p.unit_cost), 0) AS annual_gp_at_risk
    FROM products p
    JOIN daily_demand d ON p.sku_id = d.sku_id
    JOIN stockout_rate sr ON p.sku_id = sr.sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    p.abc_manual_label                                          AS abc_class,
    sr.so_pct                                                   AS stockout_rate_pct,
    gr.annual_gp_at_risk,
    ROUND(c.annual_cogs / NULLIF(ti.avg_inv_value, 0), 2)      AS inv_turnover,
    -- Score components
    ROUND(sr.so_pct * 40 / 100, 1)                             AS score_stockout,
    ROUND(MIN(gr.annual_gp_at_risk / 1000.0 * 10, 10), 1)      AS score_financial,
    CASE p.abc_manual_label WHEN 'A' THEN 20 WHEN 'B' THEN 12 ELSE 6 END AS score_abc,
    CASE WHEN c.annual_cogs / NULLIF(ti.avg_inv_value, 0) < 2.0 THEN 10 ELSE 0 END AS score_overstock,
    -- Total priority score (0–100)
    ROUND(
        (sr.so_pct * 40 / 100)
        + MIN(gr.annual_gp_at_risk / 1000.0 * 10, 10)
        + CASE p.abc_manual_label WHEN 'A' THEN 20 WHEN 'B' THEN 12 ELSE 6 END
        + CASE WHEN c.annual_cogs / NULLIF(ti.avg_inv_value, 0) < 2.0 THEN 10 ELSE 0 END,
        1
    )                                                           AS priority_score_100,
    -- Recommended action (evidence-based)
    CASE
        WHEN sr.so_pct >= 50 AND p.abc_manual_label = 'A' THEN 'URGENT: Emergency SS increase + supplier escalation'
        WHEN sr.so_pct >= 20                              THEN 'HIGH: Implement calculated ROP + increase SS now'
        WHEN c.annual_cogs / NULLIF(ti.avg_inv_value, 0) < 2.0 THEN 'MEDIUM: Pause purchasing + reduce order qty'
        WHEN sr.so_pct >= 10                              THEN 'MEDIUM: Review ROP + monitor weekly'
        ELSE 'LOW: Monthly review sufficient'
    END                                                         AS recommended_action
FROM products p
JOIN daily_demand d ON p.sku_id = d.sku_id
JOIN stockout_rate sr ON p.sku_id = sr.sku_id
JOIN sku_cogs c ON p.sku_id = c.sku_id
JOIN total_inv ti ON p.sku_id = ti.sku_id
JOIN gp_risk gr ON p.sku_id = gr.sku_id
ORDER BY priority_score_100 DESC;
