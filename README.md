# Supply Chain & Inventory Optimization
### Meridian Retail Group | Analytics Portfolio Project

> ⚠️ **All data is 100% synthetic and simulated for educational purposes only.**

---

## What This Project Does

A complete supply chain analytics case study that investigates inventory problems at a fictional electronics retailer — **Meridian Retail Group**. It identifies which products are running out of stock, which are overstocked, which suppliers are causing problems, and what to do about it.

**Built for roles:** Data Analyst · Business Analyst · Operations Analyst · Supply Chain Analyst

---

## Key Findings (from the analysis)

| Finding | Detail |
|---------|--------|
| 4 SKUs at critical stockout risk | Bluetooth Headphones, Webcam, External SSD, Mechanical Keyboard — all stocking out 20–27% of months |
| Worst supplier | DeltaSource International — 24-day lead time, only 42.6% on-time delivery |
| 4 SKUs overstocked | Monitor Stand, Desk Lamp, Cable Box, Desk Organizer — turnover below 2×/year |
| Holiday demand spike | Q4 demand runs 25–40% above baseline — inventory policy doesn't account for this |

---

## How to Open the Dashboard

**Option 1 — Simplest (just open the file):**
```
Double-click: powerbi/dashboard.html
```
Opens directly in Chrome, Edge, or Firefox. No install needed.

**Option 2 — Local server (recommended):**
```bash
cd powerbi
python -m http.server 8765
```
Then open: **http://localhost:8765**

---

## How to Run the Analysis

**Step 1 — Generate the data (one time only):**
```bash
python data/generate_data.py
```

**Step 2 — Run the Python analysis:**
```bash
python python/supply_chain_analysis.py
```
This produces 10 charts in `/images` and 7 analysis CSVs in `/data`.

**Step 3 — Run the SQL analysis (needs SQLite installed):**
```bash
sqlite3 supply_chain.db < sql/schema.sql
sqlite3 supply_chain.db < sql/supply_chain_analysis.sql
```

**Requirements:** Python 3.8+, `pandas`, `numpy`, `matplotlib`, `seaborn`
```bash
pip install pandas numpy matplotlib seaborn
```

---

## Project Files

```
project/
├── data/              Raw + analysis CSVs
├── sql/               Schema + full SQL analysis
├── python/            Python analysis script (10 sections)
├── powerbi/           Interactive dashboard (HTML/JS)
├── images/            10 matplotlib charts
├── docs/              Executive summary + data dictionary
└── README.md
```

---

## Dashboard Pages

| Page | What You See |
|------|-------------|
| Executive Overview | 6 KPIs, monthly trend, inventory health donut, management takeaways |
| Inventory Health | Turnover by SKU, inventory value, health status table |
| SKU Performance | Total demand, ABC chart, performance table |
| Stockout & Demand | Stockout rates, seasonal pattern, root cause panels |
| Supplier & Lead Time | Lead times, on-time rates, supplier risk table |
| Inventory Optimization | Safety stock chart, scenario comparison, action plan table |

---

*Meridian Retail Group is a fictional company created for this portfolio project.*
