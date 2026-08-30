-- ====================================================================
-- Supply Chain & Inventory Optimization
-- SQL Analysis Script
-- Company: Meridian Retail Group (Simulated / Educational)
-- ====================================================================
-- All data is synthetic. Results are for portfolio/educational use only.
-- Author: [Student Name]
-- Date: 2024
-- ====================================================================

-- ====================================================================
-- SECTION 1: DEMAND ANALYSIS
-- Business Question: Which SKUs have the highest demand?
-- Business Question: Are there meaningful demand patterns?
-- ====================================================================

-- 1.1 Total Units Sold and Revenue by SKU (2023–2024)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    SUM(s.units_sold)            AS total_units_sold,
    ROUND(SUM(s.revenue), 2)     AS total_revenue,
    ROUND(SUM(s.cogs), 2)        AS total_cogs,
    ROUND(AVG(s.units_sold), 1)  AS avg_daily_units,
    COUNT(DISTINCT s.date)       AS selling_days,
    ROUND(SUM(s.revenue) / NULLIF(SUM(s.units_sold), 0), 2) AS avg_selling_price
FROM sales s
JOIN products p ON s.sku_id = p.sku_id
GROUP BY p.sku_id, p.product_name, p.category
ORDER BY total_units_sold DESC;


-- 1.2 Monthly Demand by SKU (Trend Analysis)
-- Business purpose: Identify seasonal demand patterns
WITH monthly_demand AS (
    SELECT
        s.sku_id,
        p.product_name,
        p.category,
        strftime('%Y-%m', s.date)         AS year_month,
        SUM(s.units_sold)                 AS monthly_units,
        ROUND(AVG(s.units_sold), 1)       AS avg_daily_units_in_month
    FROM sales s
    JOIN products p ON s.sku_id = p.sku_id
    GROUP BY s.sku_id, p.product_name, p.category, year_month
)
SELECT
    sku_id,
    product_name,
    category,
    year_month,
    monthly_units,
    avg_daily_units_in_month,
    -- Month-over-month change
    monthly_units - LAG(monthly_units) OVER (
        PARTITION BY sku_id ORDER BY year_month
    )                                     AS mom_change,
    -- Running 3-month average (smoothed demand)
    ROUND(AVG(CAST(monthly_units AS FLOAT)) OVER (
        PARTITION BY sku_id
        ORDER BY year_month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 0)                                 AS rolling_3m_avg
FROM monthly_demand
ORDER BY sku_id, year_month;


-- 1.3 Demand Variability by SKU
-- Business Question: Which SKUs have unstable or highly variable demand?
-- High CV (Coefficient of Variation) = High demand unpredictability = Higher safety stock needed
WITH daily_sku AS (
    SELECT
        s.sku_id,
        p.product_name,
        p.category,
        s.date,
        SUM(s.units_sold) AS daily_units
    FROM sales s
    JOIN products p ON s.sku_id = p.sku_id
    GROUP BY s.sku_id, p.product_name, p.category, s.date
),
variability AS (
    SELECT
        sku_id,
        product_name,
        category,
        ROUND(AVG(CAST(daily_units AS FLOAT)), 2) AS avg_daily_demand,
        -- SQLite doesn't have STDDEV natively; approximation via variance
        ROUND(
            SQRT(
                SUM((daily_units - (SELECT AVG(CAST(d2.daily_units AS FLOAT)) FROM daily_sku d2 WHERE d2.sku_id = d1.sku_id))
                    * (daily_units - (SELECT AVG(CAST(d2.daily_units AS FLOAT)) FROM daily_sku d2 WHERE d2.sku_id = d1.sku_id)))
                / COUNT(*)
            ), 2
        ) AS demand_std,
        MIN(daily_units)   AS min_daily,
        MAX(daily_units)   AS max_daily,
        COUNT(*)           AS days_with_sales
    FROM daily_sku d1
    GROUP BY sku_id, product_name, category
)
SELECT
    sku_id,
    product_name,
    category,
    avg_daily_demand,
    demand_std,
    min_daily,
    max_daily,
    days_with_sales,
    ROUND(CAST(demand_std AS FLOAT) / NULLIF(avg_daily_demand, 0), 3) AS coeff_of_variation,
    CASE
        WHEN CAST(demand_std AS FLOAT) / NULLIF(avg_daily_demand, 0) >= 0.40 THEN 'HIGH Variability'
        WHEN CAST(demand_std AS FLOAT) / NULLIF(avg_daily_demand, 0) >= 0.20 THEN 'MEDIUM Variability'
        ELSE 'LOW Variability'
    END AS variability_label
FROM variability
ORDER BY coeff_of_variation DESC;


-- ====================================================================
-- SECTION 2: INVENTORY HEALTH ANALYSIS
-- Business Questions:
--   Which SKUs frequently experience stockouts?
--   Which SKUs are overstocked?
--   Which products are slow-moving?
--   Where is working capital tied up?
-- ====================================================================

-- 2.1 Stockout Frequency by SKU
-- A stockout is when units_on_hand = 0 at a snapshot date
WITH stockout_counts AS (
    SELECT
        i.sku_id,
        p.product_name,
        p.category,
        COUNT(*) AS total_snapshots,
        SUM(CASE WHEN i.units_on_hand = 0 THEN 1 ELSE 0 END) AS stockout_months,
        ROUND(
            100.0 * SUM(CASE WHEN i.units_on_hand = 0 THEN 1 ELSE 0 END) / COUNT(*),
            1
        ) AS stockout_rate_pct
    FROM inventory i
    JOIN products p ON i.sku_id = p.sku_id
    GROUP BY i.sku_id, p.product_name, p.category
)
SELECT
    sku_id,
    product_name,
    category,
    total_snapshots,
    stockout_months,
    stockout_rate_pct,
    CASE
        WHEN stockout_rate_pct >= 20 THEN 'CRITICAL - Frequent Stockouts'
        WHEN stockout_rate_pct >= 10 THEN 'AT RISK - Occasional Stockouts'
        WHEN stockout_rate_pct > 0  THEN 'MONITOR - Rare Stockouts'
        ELSE 'HEALTHY - No Stockouts'
    END AS stockout_status
FROM stockout_counts
ORDER BY stockout_rate_pct DESC;


-- 2.2 Average Inventory Value by SKU
-- Business purpose: Identify where working capital is concentrated
SELECT
    i.sku_id,
    p.product_name,
    p.category,
    p.supplier_id,
    ROUND(AVG(i.units_on_hand), 0)        AS avg_units_on_hand,
    ROUND(AVG(i.inventory_value), 2)      AS avg_inventory_value,
    ROUND(MAX(i.inventory_value), 2)      AS max_inventory_value,
    ROUND(MIN(i.inventory_value), 2)      AS min_inventory_value,
    p.unit_cost                           AS unit_cost
FROM inventory i
JOIN products p ON i.sku_id = p.sku_id
GROUP BY i.sku_id, p.product_name, p.category, p.supplier_id, p.unit_cost
ORDER BY avg_inventory_value DESC;


-- 2.3 Inventory Turnover Ratio by SKU
-- Inventory Turnover = COGS / Average Inventory Value
-- Higher turnover = inventory moving faster (generally better)
-- Days of Inventory = 365 / Turnover
WITH cogs_by_sku AS (
    SELECT
        sku_id,
        ROUND(SUM(cogs), 2) AS total_cogs_2yr,
        ROUND(SUM(cogs) / 2.0, 2) AS annual_cogs
    FROM sales
    GROUP BY sku_id
),
avg_inv_value AS (
    SELECT
        sku_id,
        ROUND(AVG(inventory_value), 2) AS avg_inv_value
    FROM inventory
    GROUP BY sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    c.annual_cogs,
    a.avg_inv_value,
    ROUND(c.annual_cogs / NULLIF(a.avg_inv_value, 0), 2)  AS inventory_turnover,
    ROUND(365.0 / NULLIF(c.annual_cogs / NULLIF(a.avg_inv_value, 0), 0), 0) AS days_of_inventory,
    CASE
        WHEN ROUND(c.annual_cogs / NULLIF(a.avg_inv_value, 0), 2) < 2.0  THEN 'SLOW MOVING (<2x/yr)'
        WHEN ROUND(c.annual_cogs / NULLIF(a.avg_inv_value, 0), 2) < 4.0  THEN 'MODERATE (2-4x/yr)'
        WHEN ROUND(c.annual_cogs / NULLIF(a.avg_inv_value, 0), 2) < 8.0  THEN 'HEALTHY (4-8x/yr)'
        ELSE 'FAST MOVING (>8x/yr)'
    END AS turnover_label
FROM products p
JOIN cogs_by_sku c ON p.sku_id = c.sku_id
JOIN avg_inv_value a ON p.sku_id = a.sku_id
ORDER BY inventory_turnover ASC;


-- 2.4 Inventory Concentration (Working Capital)
-- Business purpose: Top X% of SKUs holding most of the inventory value
WITH inv_total AS (
    SELECT
        sku_id,
        ROUND(AVG(inventory_value), 2) AS avg_inv_value
    FROM inventory
    GROUP BY sku_id
),
ranked AS (
    SELECT
        i.sku_id,
        p.product_name,
        p.category,
        i.avg_inv_value,
        SUM(i.avg_inv_value) OVER () AS total_inv_value,
        ROUND(100.0 * i.avg_inv_value / SUM(i.avg_inv_value) OVER (), 2) AS pct_of_total,
        SUM(100.0 * i.avg_inv_value / SUM(i.avg_inv_value) OVER ()) OVER (
            ORDER BY i.avg_inv_value DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_pct,
        ROW_NUMBER() OVER (ORDER BY i.avg_inv_value DESC) AS inv_rank
    FROM inv_total i
    JOIN products p ON i.sku_id = p.sku_id
)
SELECT
    inv_rank,
    sku_id,
    product_name,
    category,
    avg_inv_value,
    pct_of_total,
    ROUND(cumulative_pct, 1) AS cumulative_pct
FROM ranked
ORDER BY inv_rank;


-- ====================================================================
-- SECTION 3: ABC CLASSIFICATION
-- Business purpose: Prioritize SKUs by inventory value contribution
-- A = Top 80% of value
-- B = Next 15% of value
-- C = Bottom 5% of value
-- ====================================================================

WITH sku_cogs AS (
    SELECT
        sku_id,
        SUM(cogs) AS total_cogs
    FROM sales
    GROUP BY sku_id
),
ranked_cogs AS (
    SELECT
        s.sku_id,
        p.product_name,
        p.category,
        s.total_cogs,
        SUM(s.total_cogs) OVER () AS grand_total_cogs,
        ROUND(100.0 * s.total_cogs / SUM(s.total_cogs) OVER (), 2) AS pct_of_cogs,
        SUM(100.0 * s.total_cogs / SUM(s.total_cogs) OVER ()) OVER (
            ORDER BY s.total_cogs DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_pct
    FROM sku_cogs s
    JOIN products p ON s.sku_id = p.sku_id
)
SELECT
    sku_id,
    product_name,
    category,
    ROUND(total_cogs, 2) AS total_cogs,
    ROUND(pct_of_cogs, 2) AS pct_of_cogs,
    ROUND(cumulative_pct, 1) AS cumulative_pct,
    CASE
        WHEN cumulative_pct <= 80 THEN 'A - High Value'
        WHEN cumulative_pct <= 95 THEN 'B - Medium Value'
        ELSE 'C - Low Value'
    END AS abc_class
FROM ranked_cogs
ORDER BY total_cogs DESC;


-- ====================================================================
-- SECTION 4: SUPPLIER ANALYSIS
-- Business Questions:
--   Which suppliers have long lead times?
--   Which suppliers have unreliable delivery performance?
--   Are supplier problems linked to stockout risk?
-- ====================================================================

-- 4.1 Supplier Lead Time & Reliability Summary
SELECT
    po.supplier_id,
    s.supplier_name,
    s.region,
    COUNT(po.po_id)                                      AS total_orders,
    ROUND(AVG(po.lead_time_days), 1)                     AS avg_actual_lead_time,
    s.avg_lead_time_days                                 AS expected_lead_time,
    ROUND(AVG(po.lead_time_days) - s.avg_lead_time_days, 1) AS avg_delay_vs_expected,
    ROUND(
        100.0 * SUM(CASE WHEN po.is_on_time = 1 THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS on_time_rate_pct,
    SUM(CASE WHEN po.is_on_time = 0 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(AVG(po.delay_days), 1)                         AS avg_delay_days_when_late
FROM purchase_orders po
JOIN suppliers s ON po.supplier_id = s.supplier_id
GROUP BY po.supplier_id, s.supplier_name, s.region, s.avg_lead_time_days
ORDER BY on_time_rate_pct ASC;


-- 4.2 Supplier Performance by SKU
-- Business purpose: Identify which product/supplier combinations are most problematic
SELECT
    po.sku_id,
    p.product_name,
    po.supplier_id,
    s.supplier_name,
    COUNT(po.po_id)                   AS total_pos,
    ROUND(AVG(po.lead_time_days), 1)  AS avg_lead_time,
    ROUND(
        100.0 * SUM(CASE WHEN po.is_on_time = 1 THEN 1 ELSE 0 END) / COUNT(*),
        1
    ) AS on_time_pct,
    ROUND(AVG(po.delay_days), 1)      AS avg_delay_days
FROM purchase_orders po
JOIN products p ON po.sku_id = p.sku_id
JOIN suppliers s ON po.supplier_id = s.supplier_id
GROUP BY po.sku_id, p.product_name, po.supplier_id, s.supplier_name
ORDER BY avg_delay_days DESC;


-- 4.3 Supplier Risk Score
-- Combines lead time and reliability into a simple risk signal
WITH supplier_stats AS (
    SELECT
        po.supplier_id,
        s.supplier_name,
        ROUND(AVG(po.lead_time_days), 1) AS avg_lead_time,
        ROUND(
            100.0 * SUM(CASE WHEN po.is_on_time = 1 THEN 1 ELSE 0 END) / COUNT(*),
            1
        ) AS on_time_pct
    FROM purchase_orders po
    JOIN suppliers s ON po.supplier_id = s.supplier_id
    GROUP BY po.supplier_id, s.supplier_name
)
SELECT
    supplier_id,
    supplier_name,
    avg_lead_time,
    on_time_pct,
    -- Risk score: longer lead time + lower on-time = higher risk
    ROUND(avg_lead_time * (1 - on_time_pct / 100.0), 2) AS risk_score,
    CASE
        WHEN avg_lead_time > 14 AND on_time_pct < 75 THEN 'HIGH RISK'
        WHEN avg_lead_time > 10 OR on_time_pct < 85  THEN 'MEDIUM RISK'
        ELSE 'LOW RISK'
    END AS supplier_risk_label
FROM supplier_stats
ORDER BY risk_score DESC;


-- ====================================================================
-- SECTION 5: REORDER POINT CALCULATION
-- Business purpose: Determine when to reorder each SKU
-- Formula:
--   Average Lead-Time Demand = Avg Daily Demand * Lead Time (days)
--   Safety Stock = Z * Demand Std * SQRT(Lead Time)
--   Reorder Point = Lead-Time Demand + Safety Stock
--   (Z = 1.65 for ~95% service level)
-- ====================================================================

WITH daily_demand AS (
    -- Average and std of daily demand per SKU
    SELECT
        s.sku_id,
        AVG(CAST(s.units_sold AS FLOAT))     AS avg_daily_demand,
        -- approximate std dev
        SQRT(
            SUM((s.units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT)) FROM sales s2 WHERE s2.sku_id = s.sku_id))
                * (s.units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT)) FROM sales s2 WHERE s2.sku_id = s.sku_id)))
            / COUNT(*)
        ) AS demand_std
    FROM sales s
    GROUP BY s.sku_id
),
supplier_lead AS (
    -- Average lead time per SKU from purchase orders
    SELECT
        sku_id,
        ROUND(AVG(CAST(lead_time_days AS FLOAT)), 1) AS avg_lead_time_days
    FROM purchase_orders
    GROUP BY sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    ROUND(d.avg_daily_demand, 2)                                        AS avg_daily_demand,
    ROUND(d.demand_std, 2)                                              AS demand_std,
    ROUND(sl.avg_lead_time_days, 1)                                     AS avg_lead_time_days,
    -- Lead-time demand
    ROUND(d.avg_daily_demand * sl.avg_lead_time_days, 0)                AS lead_time_demand,
    -- Safety stock at Z=1.65 (95% service level)
    ROUND(1.65 * d.demand_std * SQRT(sl.avg_lead_time_days), 0)         AS safety_stock_95pct,
    -- Reorder point
    ROUND(
        (d.avg_daily_demand * sl.avg_lead_time_days)
        + (1.65 * d.demand_std * SQRT(sl.avg_lead_time_days)),
        0
    )                                                                   AS reorder_point,
    p.reorder_quantity
FROM products p
JOIN daily_demand d ON p.sku_id = d.sku_id
JOIN supplier_lead sl ON p.sku_id = sl.sku_id
ORDER BY reorder_point DESC;


-- ====================================================================
-- SECTION 6: SKU PRIORITY ACTION FRAMEWORK
-- Business purpose: Surface the SKUs that require immediate attention
-- Combines: stockout risk, inventory health, supplier risk, turnover
-- ====================================================================

WITH demand_stats AS (
    SELECT
        sku_id,
        ROUND(AVG(CAST(units_sold AS FLOAT)), 2) AS avg_daily_demand,
        SQRT(
            SUM((units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT)) FROM sales s2 WHERE s2.sku_id = s.sku_id))
                * (units_sold - (SELECT AVG(CAST(s2.units_sold AS FLOAT)) FROM sales s2 WHERE s2.sku_id = s.sku_id)))
            / COUNT(*)
        ) AS demand_std
    FROM sales s
    GROUP BY sku_id
),
stockout_rates AS (
    SELECT
        sku_id,
        ROUND(100.0 * SUM(CASE WHEN units_on_hand = 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS stockout_rate
    FROM inventory
    GROUP BY sku_id
),
turnover AS (
    SELECT
        s.sku_id,
        ROUND(SUM(s.cogs) / 2.0, 2) AS annual_cogs
    FROM sales s
    GROUP BY s.sku_id
),
avg_inv AS (
    SELECT
        sku_id,
        ROUND(AVG(inventory_value), 2) AS avg_inv_value
    FROM inventory
    GROUP BY sku_id
),
supplier_lt AS (
    SELECT
        po.sku_id,
        ROUND(AVG(po.lead_time_days), 1) AS avg_lt,
        ROUND(
            100.0 * SUM(CASE WHEN po.is_on_time = 1 THEN 1 ELSE 0 END) / COUNT(*),
            1
        ) AS on_time_pct
    FROM purchase_orders po
    GROUP BY po.sku_id
)
SELECT
    p.sku_id,
    p.product_name,
    p.category,
    p.abc_manual_label AS abc_class,
    ROUND(d.avg_daily_demand, 1)                                   AS avg_daily_demand,
    so.stockout_rate                                               AS stockout_rate_pct,
    ROUND(t.annual_cogs / NULLIF(ai.avg_inv_value, 0), 2)          AS inventory_turnover,
    sl.avg_lt                                                      AS avg_lead_time_days,
    sl.on_time_pct                                                 AS supplier_on_time_pct,
    ai.avg_inv_value                                               AS avg_inv_value,
    -- Simple inventory health classification
    CASE
        WHEN so.stockout_rate >= 20                                             THEN 'CRITICAL - Stockout Risk'
        WHEN so.stockout_rate >= 10                                             THEN 'AT RISK - Monitor Closely'
        WHEN ROUND(t.annual_cogs / NULLIF(ai.avg_inv_value, 0), 2) < 2.0       THEN 'SLOW MOVING - Reduce Stock'
        WHEN ai.avg_inv_value > 3000 AND ROUND(t.annual_cogs / NULLIF(ai.avg_inv_value, 0), 2) < 3.0 THEN 'OVERSTOCKED'
        ELSE 'HEALTHY'
    END AS health_status,
    -- Recommended action
    CASE
        WHEN so.stockout_rate >= 20 AND sl.on_time_pct < 75 THEN 'URGENT: Increase Safety Stock + Review Supplier'
        WHEN so.stockout_rate >= 20                         THEN 'URGENT: Increase Safety Stock'
        WHEN so.stockout_rate >= 10                         THEN 'ACTION: Review Reorder Point'
        WHEN ROUND(t.annual_cogs / NULLIF(ai.avg_inv_value, 0), 2) < 2.0 THEN 'ACTION: Reduce Order Quantity'
        WHEN sl.on_time_pct < 75                            THEN 'ACTION: Investigate Supplier'
        ELSE 'MONITOR'
    END AS recommended_action,
    CASE
        WHEN so.stockout_rate >= 20 THEN 'HIGH'
        WHEN so.stockout_rate >= 10 THEN 'MEDIUM'
        WHEN ROUND(t.annual_cogs / NULLIF(ai.avg_inv_value, 0), 2) < 2.0 THEN 'MEDIUM'
        ELSE 'LOW'
    END AS priority
FROM products p
JOIN demand_stats d    ON p.sku_id = d.sku_id
JOIN stockout_rates so ON p.sku_id = so.sku_id
JOIN turnover t        ON p.sku_id = t.sku_id
JOIN avg_inv ai        ON p.sku_id = ai.sku_id
JOIN supplier_lt sl    ON p.sku_id = sl.sku_id
ORDER BY
    CASE WHEN so.stockout_rate >= 20 THEN 1
         WHEN so.stockout_rate >= 10 THEN 2
         ELSE 3 END,
    ai.avg_inv_value DESC;
