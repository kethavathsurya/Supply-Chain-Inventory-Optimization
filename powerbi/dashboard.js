/* ==========================================================================
   Supply Chain Dashboard — JavaScript
   Data: Simulated / Educational Use Only
   ========================================================================== */

// ─────────────────────────────────────────────────────────────────────────────
// DATASET (derived from Python analysis output)
// ─────────────────────────────────────────────────────────────────────────────

const SKU_DATA = [
  { id:"SKU001", name:"Bluetooth Headphones Pro",  cat:"Audio",         abc:"A", units:5834, rev:445450, demand:12.0, cv:0.25, turnover:6.2, stockout:22.0, health:"Stockout Risk",  invVal:42500, ss:98,  rop:210, lt:6.7  },
  { id:"SKU002", name:"USB-C Charging Hub",        cat:"Accessories",   abc:"A", units:7653, rev:344308, demand:18.0, cv:0.20, turnover:5.8, stockout:4.2,  health:"Healthy",        invVal:61200, ss:72,  rop:322, lt:14.8 },
  { id:"SKU003", name:"Wireless Keyboard Elite",   cat:"Input Devices", abc:"A", units:4842, rev:298385, demand:10.0, cv:0.30, turnover:4.9, stockout:5.1,  health:"Healthy",        invVal:38400, ss:88,  rop:202, lt:11.0 },
  { id:"SKU004", name:"Ergonomic Mouse",           cat:"Input Devices", abc:"A", units:9346, rev:280286, demand:22.0, cv:0.15, turnover:5.5, stockout:3.3,  health:"Healthy",        invVal:37500, ss:52,  rop:315, lt:6.7  },
  { id:"SKU005", name:"Monitor Stand Adjustable",  cat:"Furniture",     abc:"B", units:2744, rev:138176, demand:6.0,  cv:0.40, turnover:1.4, stockout:2.1,  health:"Overstocked",    invVal:55000, ss:120, rop:180, lt:24.2 },
  { id:"SKU006", name:"Laptop Sleeve 15-inch",     cat:"Accessories",   abc:"B", units:6480, rev:138169, demand:15.0, cv:0.18, turnover:4.1, stockout:3.0,  health:"Healthy",        invVal:18900, ss:54,  rop:128, lt:4.6  },
  { id:"SKU007", name:"HDMI Cable 2m",             cat:"Cables",        abc:"C", units:14073,rev:140540, demand:35.0, cv:0.12, turnover:7.8, stockout:1.2,  health:"Healthy",        invVal:21000, ss:40,  rop:222, lt:4.6  },
  { id:"SKU008", name:"Webcam HD 1080p",           cat:"Video",         abc:"A", units:3140, rev:345038, demand:8.0,  cv:0.35, turnover:5.2, stockout:23.5, health:"Stockout Risk",  invVal:28600, ss:115, rop:226, lt:11.0 },
  { id:"SKU009", name:"External SSD 1TB",          cat:"Storage",       abc:"A", units:1960, rev:313260, demand:5.0,  cv:0.45, turnover:4.8, stockout:27.0, health:"Stockout Risk",  invVal:14600, ss:148, rop:270, lt:24.2 },
  { id:"SKU010", name:"Desk Lamp LED",             cat:"Lighting",      abc:"C", units:3888, rev:136157, demand:9.0,  cv:0.28, turnover:1.8, stockout:1.8,  health:"Overstocked",    invVal:42000, ss:88,  rop:192, lt:24.2 },
  { id:"SKU011", name:"Portable Power Bank",       cat:"Power",         abc:"A", units:6048, rev:290941, demand:14.0, cv:0.22, turnover:5.6, stockout:4.5,  health:"Healthy",        invVal:30800, ss:82,  rop:196, lt:6.7  },
  { id:"SKU012", name:"Screen Cleaning Kit",       cat:"Accessories",   abc:"C", units:10648,rev:138360, demand:25.0, cv:0.10, turnover:6.3, stockout:0.5,  health:"Healthy",        invVal:14400, ss:26,  rop:141, lt:4.6  },
  { id:"SKU013", name:"Cable Management Box",      cat:"Accessories",   abc:"C", units:5184, rev:145107, demand:12.0, cv:0.15, turnover:1.6, stockout:1.4,  health:"Overstocked",    invVal:52500, ss:54,  rop:172, lt:24.2 },
  { id:"SKU014", name:"Mechanical Keyboard",       cat:"Input Devices", abc:"A", units:1728, rev:213344, demand:4.0,  cv:0.50, turnover:4.5, stockout:25.3, health:"Stockout Risk",  invVal:11600, ss:168, rop:265, lt:24.2 },
  { id:"SKU015", name:"Gaming Headset",            cat:"Audio",         abc:"A", units:3024, rev:263773, demand:7.0,  cv:0.30, turnover:5.0, stockout:3.8,  health:"Healthy",        invVal:29400, ss:92,  rop:190, lt:6.7  },
  { id:"SKU016", name:"Smart Surge Protector",     cat:"Power",         abc:"A", units:4320, rev:247578, demand:10.0, cv:0.20, turnover:4.8, stockout:4.2,  health:"Healthy",        invVal:38400, ss:70,  rop:192, lt:11.0 },
  { id:"SKU017", name:"Desk Organizer Set",        cat:"Furniture",     abc:"C", units:3456, rev:103634, demand:8.0,  cv:0.35, turnover:1.5, stockout:1.8,  health:"Overstocked",    invVal:38400, ss:110, rop:220, lt:24.2 },
  { id:"SKU018", name:"Laptop Stand Aluminum",     cat:"Furniture",     abc:"A", units:2592, rev:160067, demand:6.0,  cv:0.40, turnover:4.2, stockout:5.0,  health:"Healthy",        invVal:29400, ss:118, rop:242, lt:11.0 },
  { id:"SKU019", name:"Wireless Mouse Compact",    cat:"Input Devices", abc:"A", units:6912, rev:240311, demand:16.0, cv:0.18, turnover:5.3, stockout:3.5,  health:"Healthy",        invVal:37800, ss:60,  rop:198, lt:4.6  },
  { id:"SKU020", name:"Type-C to HDMI Adapter",   cat:"Cables",        abc:"A", units:8541, rev:153652, demand:20.0, cv:0.12, turnover:5.9, stockout:2.2,  health:"Healthy",        invVal:24480, ss:32,  rop:172, lt:14.8 },
];

const SUPPLIER_DATA = [
  { name:"Apex Logistics Co.",        lt:6.7,  otr:96.2, risk:"LOW",    skus:"SKU001, SKU004, SKU011, SKU015" },
  { name:"BlueLine Distributors",     lt:14.8, otr:73.1, risk:"HIGH",   skus:"SKU002, SKU009, SKU014, SKU020" },
  { name:"Coastal Supply Partners",   lt:11.0, otr:82.7, risk:"MEDIUM", skus:"SKU003, SKU008, SKU016, SKU018" },
  { name:"DeltaSource International", lt:24.2, otr:42.6, risk:"HIGH",   skus:"SKU005, SKU010, SKU013, SKU017" },
  { name:"Eastfield Wholesale",       lt:4.6,  otr:99.0, risk:"LOW",    skus:"SKU006, SKU007, SKU012, SKU019" },
];

const MONTHLY_DATA = {
  labels: ["Jan-23","Feb-23","Mar-23","Apr-23","May-23","Jun-23","Jul-23","Aug-23","Sep-23",
           "Oct-23","Nov-23","Dec-23","Jan-24","Feb-24","Mar-24","Apr-24","May-24","Jun-24",
           "Jul-24","Aug-24","Sep-24","Oct-24","Nov-24","Dec-24"],
  units:  [12840,11960,13580,14360,14050,13140,12480,12800,14400,15200,19000,21300,
           12950,12100,13700,14480,14180,13250,12610,12890,14520,15310,19200,21500],
};

const SEASONAL_FACTORS = {
  labels: ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"],
  values: [0.80, 0.75, 0.85, 0.90, 0.88, 0.82, 0.78, 0.80, 0.90, 0.95, 1.25, 1.40],
};

// ─────────────────────────────────────────────────────────────────────────────
// COLOR CONFIG
// ─────────────────────────────────────────────────────────────────────────────
const C = {
  blue:   "#2E4057",
  teal:   "#048A81",
  amber:  "#E58C32",
  red:    "#C1292E",
  green:  "#3A7D44",
  purple: "#5C4472",
  grey:   "#8D99AE",
};

const HEALTH_COLORS = {
  "Healthy"       : C.green,
  "Stockout Risk" : C.red,
  "Overstocked"   : C.purple,
  "Slow Moving"   : C.grey,
  "At Risk"       : C.amber,
};

const ACTION_DATA = [
  { priority:"HIGH",   sku:"SKU001", name:"Bluetooth Headphones Pro",  situation:"$135.8K GP at risk (70.8% stockout)",  cause:"Q4 demand spike (+35%) exceeds safety buffer",      action:"Increase safety stock to 98 units & establish Oct seasonal buffer" },
  { priority:"HIGH",   sku:"SKU008", name:"Webcam HD 1080p",           situation:"$110.3K GP at risk (75.0% stockout)",  cause:"High demand variability (CV=0.35) + low ROP",       action:"Raise ROP to 226 units; review reorder frequency" },
  { priority:"HIGH",   sku:"SKU009", name:"External SSD 1TB",          situation:"$100.2K GP at risk (70.8% stockout)",  cause:"DeltaSource: 24-day LT + 57.4% late delivery",      action:"Qualify backup supplier urgently; expand safety stock buffer" },
  { priority:"HIGH",   sku:"SKU014", name:"Mechanical Keyboard",       situation:"$81.9K GP at risk (83.3% stockout)",   cause:"DeltaSource LT failure (5-mo consecutive stockout)",action:"Qualify backup supplier; issue immediate DeltaSource escalation" },
  { priority:"MEDIUM", sku:"SKU005", name:"Monitor Stand Adjustable",  situation:"$49.2K capital trapped (2.8x turnover)",cause:"Order quantities set above actual daily demand",     action:"Freeze new POs; target 40% stock reduction over 90 days" },
  { priority:"MEDIUM", sku:"SKU010", name:"Desk Lamp LED",             situation:"$41.5K capital trapped (3.1x turnover)",cause:"Order quantities set above actual daily demand",     action:"Freeze new POs; run promotional clearance" },
  { priority:"MEDIUM", sku:"SKU013", name:"Cable Management Box",      situation:"$51.2K capital trapped (2.8x turnover)",cause:"Excessive order batching on slow-moving SKU",     action:"Freeze new POs; evaluate SKU rationalization" },
  { priority:"MEDIUM", sku:"SKU017", name:"Desk Organizer Set",        situation:"$38.8K capital trapped (2.6x turnover)",cause:"Excess purchasing on declining category",          action:"Freeze new POs; review product continuation" },
  { priority:"LOW",    sku:"SKU002", name:"USB-C Charging Hub",        situation:"Healthy — supplied by BlueLine",    cause:"BlueLine OTD 73.1% (medium risk supplier)",         action:"Monitor monthly; establish SLA penalty clauses" },
  { priority:"LOW",    sku:"SKU020", name:"Type-C to HDMI Adapter",   situation:"Healthy — supplied by BlueLine",    cause:"BlueLine OTD 73.1% (medium risk supplier)",         action:"Monitor monthly; track delivery lead times" },
];

// ─────────────────────────────────────────────────────────────────────────────
// STATE
// ─────────────────────────────────────────────────────────────────────────────
let charts = {};
let filteredSKUs = [...SKU_DATA];

// ─────────────────────────────────────────────────────────────────────────────
// NAVIGATION
// ─────────────────────────────────────────────────────────────────────────────
function switchPage(pageId, navEl) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(n => n.classList.remove("active"));
  document.getElementById(`page-${pageId}`).classList.add("active");
  if (navEl) navEl.classList.add("active");

  // Render charts lazily on first visit
  setTimeout(() => renderPageCharts(pageId), 50);
}

// ─────────────────────────────────────────────────────────────────────────────
// FILTER
// ─────────────────────────────────────────────────────────────────────────────
function applyFilters() {
  const cat = document.getElementById("categoryFilter").value;
  const abc = document.getElementById("abcFilter").value;
  filteredSKUs = SKU_DATA.filter(s =>
    (cat === "all" || s.cat === cat) &&
    (abc === "all" || s.abc === abc)
  );
  rebuildAllCharts();
  buildTables();
}

// ─────────────────────────────────────────────────────────────────────────────
// CHART HELPERS
// ─────────────────────────────────────────────────────────────────────────────
function destroyChart(id) {
  if (charts[id]) { charts[id].destroy(); delete charts[id]; }
}

function chartDefaults() {
  return {
    plugins: {
      legend: { display: false },
      tooltip: { padding: 10, cornerRadius: 6, bodyFont: { size: 11 }, titleFont: { size: 11 } }
    },
    scales: {
      x: { grid: { display: false }, ticks: { font: { size: 10 } } },
      y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 10 } } }
    }
  };
}

// ─────────────────────────────────────────────────────────────────────────────
// RENDER ALL CHARTS FOR A PAGE
// ─────────────────────────────────────────────────────────────────────────────
function renderPageCharts(pageId) {
  switch (pageId) {
    case "overview":  renderOverviewCharts();  break;
    case "health":    renderHealthCharts();    break;
    case "skuperf":   renderSkuCharts();       break;
    case "stockout":  renderStockoutCharts();  break;
    case "supplier":  renderSupplierCharts();  break;
    case "optimize":  renderOptimizeCharts();  break;
  }
}

function rebuildAllCharts() {
  const activePage = document.querySelector(".page.active");
  if (activePage) {
    const pageId = activePage.id.replace("page-", "");
    Object.keys(charts).forEach(k => { if (charts[k]) charts[k].destroy(); });
    charts = {};
    renderPageCharts(pageId);
  }
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 1: OVERVIEW
// ─────────────────────────────────────────────────────────────────────────────
function renderOverviewCharts() {
  destroyChart("monthlyDemand");
  destroyChart("healthDonut");

  // Monthly Demand Line
  const ctx1 = document.getElementById("monthlyDemandChart").getContext("2d");
  charts.monthlyDemand = new Chart(ctx1, {
    type: "line",
    data: {
      labels: MONTHLY_DATA.labels,
      datasets: [{
        label: "Monthly Units",
        data: MONTHLY_DATA.units,
        borderColor: C.blue,
        backgroundColor: "rgba(46,64,87,0.08)",
        fill: true,
        tension: 0.3,
        pointRadius: 3,
        pointBackgroundColor: C.blue,
        borderWidth: 2,
      }]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        legend: { display: false },
        annotation: {}
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 }, maxRotation: 45 } },
        y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 10 } } }
      }
    }
  });

  // Health Donut
  const healthCounts = {};
  filteredSKUs.forEach(s => { healthCounts[s.health] = (healthCounts[s.health] || 0) + 1; });
  const hLabels = Object.keys(healthCounts);
  const hValues = hLabels.map(l => healthCounts[l]);
  const hColors = hLabels.map(l => HEALTH_COLORS[l] || C.grey);

  const ctx2 = document.getElementById("healthDonutChart").getContext("2d");
  charts.healthDonut = new Chart(ctx2, {
    type: "doughnut",
    data: {
      labels: hLabels,
      datasets: [{ data: hValues, backgroundColor: hColors, borderWidth: 2, borderColor: "#fff" }]
    },
    options: {
      cutout: "62%",
      plugins: {
        legend: {
          display: true,
          position: "bottom",
          labels: { font: { size: 10 }, padding: 8, boxWidth: 10 }
        },
        tooltip: { padding: 8, cornerRadius: 6 }
      }
    }
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 2: INVENTORY HEALTH
// ─────────────────────────────────────────────────────────────────────────────
function renderHealthCharts() {
  destroyChart("turnover"); destroyChart("invValue");

  const sorted = [...filteredSKUs].sort((a,b) => a.turnover - b.turnover);

  // Turnover
  const ctx1 = document.getElementById("turnoverChart").getContext("2d");
  charts.turnover = new Chart(ctx1, {
    type: "bar",
    data: {
      labels: sorted.map(s => s.id),
      datasets: [{
        label: "Inventory Turnover",
        data: sorted.map(s => s.turnover),
        backgroundColor: sorted.map(s =>
          s.turnover < 2 ? C.red : s.turnover < 4 ? C.amber : C.teal
        ),
        borderRadius: 4,
        barPercentage: 0.7
      }]
    },
    options: {
      indexAxis: "y",
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        legend: { display: false },
        tooltip: {
          callbacks: {
            title: (items) => {
              const idx = sorted[items[0].dataIndex];
              return idx ? idx.name : "";
            },
            label: (item) => ` ${item.raw.toFixed(1)}x per year`
          }
        }
      },
      scales: {
        x: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 } } },
        y: { grid: { display: false }, ticks: { font: { size: 9 } } }
      }
    }
  });

  // Inventory Value
  const sortedByVal = [...filteredSKUs].sort((a,b) => a.invVal - b.invVal);
  const ctx2 = document.getElementById("invValueChart").getContext("2d");
  charts.invValue = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: sortedByVal.map(s => s.id),
      datasets: [{
        label: "Avg Inventory Value",
        data: sortedByVal.map(s => s.invVal),
        backgroundColor: sortedByVal.map(s => HEALTH_COLORS[s.health] || C.teal),
        borderRadius: 4,
        barPercentage: 0.7
      }]
    },
    options: {
      indexAxis: "y",
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            title: (items) => sortedByVal[items[0].dataIndex]?.name || "",
            label: (item) => ` $${item.raw.toLocaleString()}`
          }
        }
      },
      scales: {
        x: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 }, callback: v => `$${(v/1000).toFixed(0)}k` } },
        y: { grid: { display: false }, ticks: { font: { size: 9 } } }
      }
    }
  });

  buildHealthTable();
}

function buildHealthTable() {
  const tbody = document.getElementById("healthTableBody");
  if (!tbody) return;
  tbody.innerHTML = filteredSKUs.map(s => `
    <tr>
      <td><strong>${s.id}</strong></td>
      <td>${s.name}</td>
      <td>${s.cat}</td>
      <td><span class="badge ${healthBadgeClass(s.health)}">${s.health}</span></td>
      <td>${s.stockout.toFixed(1)}%</td>
      <td>${s.turnover.toFixed(1)}x</td>
      <td>$${s.invVal.toLocaleString()}</td>
    </tr>
  `).join("");
}

function healthBadgeClass(h) {
  if (h === "Stockout Risk") return "badge-red";
  if (h === "Overstocked") return "badge-blue";
  if (h === "Slow Moving") return "";
  return "badge-green";
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 3: SKU PERFORMANCE
// ─────────────────────────────────────────────────────────────────────────────
function renderSkuCharts() {
  destroyChart("demandBySku"); destroyChart("abc");

  const sorted = [...filteredSKUs].sort((a,b) => a.units - b.units);

  const ctx1 = document.getElementById("demandBySkuChart").getContext("2d");
  charts.demandBySku = new Chart(ctx1, {
    type: "bar",
    data: {
      labels: sorted.map(s => s.id),
      datasets: [{
        label: "Total Units Sold",
        data: sorted.map(s => s.units),
        backgroundColor: sorted.map(s =>
          s.cv >= 0.40 ? C.red : s.cv >= 0.20 ? C.amber : C.teal
        ),
        borderRadius: 4,
        barPercentage: 0.7
      }]
    },
    options: {
      indexAxis: "y",
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            title: (items) => sorted[items[0].dataIndex]?.name || "",
            label: (item) => ` ${item.raw.toLocaleString()} units`
          }
        }
      },
      scales: {
        x: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 }, callback: v => v.toLocaleString() } },
        y: { grid: { display: false }, ticks: { font: { size: 9 } } }
      }
    }
  });

  // ABC
  const abcSorted = [...filteredSKUs].sort((a,b) => b.rev - a.rev);
  const cumRev = [];
  let total = filteredSKUs.reduce((s,x) => s + x.rev, 0);
  let running = 0;
  abcSorted.forEach(s => { running += s.rev; cumRev.push((running/total*100).toFixed(1)); });

  const ctx2 = document.getElementById("abcChart").getContext("2d");
  charts.abc = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: abcSorted.map(s => s.id),
      datasets: [
        {
          label: "Revenue",
          data: abcSorted.map(s => s.rev),
          backgroundColor: abcSorted.map(s => s.abc === "A" ? C.blue : s.abc === "B" ? C.teal : C.grey),
          borderRadius: 4,
          yAxisID: "y",
          barPercentage: 0.6
        },
        {
          type: "line",
          label: "Cumulative %",
          data: cumRev,
          borderColor: C.amber,
          backgroundColor: "transparent",
          borderWidth: 2,
          pointRadius: 2,
          yAxisID: "y2"
        }
      ]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        legend: {
          display: true,
          labels: { font: { size: 9 }, boxWidth: 10 }
        }
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 8 }, maxRotation: 45 } },
        y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 }, callback: v => `$${(v/1000).toFixed(0)}k` }, position: "left" },
        y2: { ticks: { font: { size: 9 }, callback: v => `${v}%` }, position: "right", grid: { display: false }, min: 0, max: 100 }
      }
    }
  });

  buildSkuPerfTable();
}

function buildSkuPerfTable() {
  const tbody = document.getElementById("skuPerfTableBody");
  if (!tbody) return;
  const sorted = [...filteredSKUs].sort((a,b) => b.units - a.units);
  tbody.innerHTML = sorted.map(s => `
    <tr>
      <td><strong>${s.id}</strong></td>
      <td>${s.name}</td>
      <td>${s.cat}</td>
      <td><span class="badge ${s.abc === 'A' ? 'badge-blue' : s.abc === 'B' ? 'badge-amber' : ''}">${s.abc}</span></td>
      <td>${s.units.toLocaleString()}</td>
      <td>${s.demand.toFixed(1)}</td>
      <td>${s.cv >= 0.40 ? '<span class="badge badge-red">' : s.cv >= 0.20 ? '<span class="badge badge-amber">' : '<span class="badge badge-green">'}${s.cv.toFixed(2)}</span></td>
      <td>$${s.rev.toLocaleString()}</td>
    </tr>
  `).join("");
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 4: STOCKOUT & DEMAND
// ─────────────────────────────────────────────────────────────────────────────
function renderStockoutCharts() {
  destroyChart("stockout"); destroyChart("seasonal");

  const sorted = [...filteredSKUs].sort((a,b) => b.stockout - a.stockout);

  const ctx1 = document.getElementById("stockoutChart").getContext("2d");
  charts.stockout = new Chart(ctx1, {
    type: "bar",
    data: {
      labels: sorted.map(s => s.id),
      datasets: [{
        label: "Stockout Rate (%)",
        data: sorted.map(s => s.stockout),
        backgroundColor: sorted.map(s =>
          s.stockout >= 20 ? C.red : s.stockout >= 10 ? C.amber : C.teal
        ),
        borderRadius: 4,
        barPercentage: 0.65
      }]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            title: (items) => sorted[items[0].dataIndex]?.name || "",
            label: (item) => ` ${item.raw.toFixed(1)}% of months`
          }
        }
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 }, maxRotation: 45 } },
        y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 10 }, callback: v => `${v}%` } }
      }
    }
  });

  // Seasonal
  const ctx2 = document.getElementById("seasonalChart").getContext("2d");
  charts.seasonal = new Chart(ctx2, {
    type: "line",
    data: {
      labels: SEASONAL_FACTORS.labels,
      datasets: [{
        label: "Demand Index",
        data: SEASONAL_FACTORS.values,
        borderColor: C.teal,
        backgroundColor: "rgba(4,138,129,0.10)",
        fill: true,
        tension: 0.3,
        pointRadius: 5,
        pointBackgroundColor: SEASONAL_FACTORS.values.map(v =>
          v >= 1.20 ? C.red : v >= 1.00 ? C.amber : C.teal
        ),
        borderWidth: 2,
      }]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: { callbacks: { label: (item) => ` Index: ${item.raw.toFixed(2)} (1.0 = baseline)` } }
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 } } },
        y: {
          grid: { color: "#EEF1F6" },
          ticks: { font: { size: 9 } },
          min: 0.5, max: 1.6,
          title: { display: true, text: "Demand Index (1.0 = baseline)", font: { size: 9 } }
        }
      }
    }
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 5: SUPPLIER
// ─────────────────────────────────────────────────────────────────────────────
function renderSupplierCharts() {
  destroyChart("leadTime"); destroyChart("onTime");

  const riskColor = (risk) =>
    risk === "HIGH" ? C.red : risk === "MEDIUM" ? C.amber : C.teal;

  const ctx1 = document.getElementById("leadTimeChart").getContext("2d");
  charts.leadTime = new Chart(ctx1, {
    type: "bar",
    data: {
      labels: SUPPLIER_DATA.map(s => s.name.split(" ").slice(0,2).join(" ")),
      datasets: [{
        label: "Avg Lead Time (days)",
        data: SUPPLIER_DATA.map(s => s.lt),
        backgroundColor: SUPPLIER_DATA.map(s => riskColor(s.risk)),
        borderRadius: 6,
        barPercentage: 0.55
      }]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            title: (items) => SUPPLIER_DATA[items[0].dataIndex]?.name || "",
            label: (item) => ` ${item.raw} days avg lead time`
          }
        },
        annotation: {}
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 } } },
        y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 } }, title: { display: true, text: "Days", font: { size: 9 } } }
      }
    }
  });

  const ctx2 = document.getElementById("onTimeChart").getContext("2d");
  charts.onTime = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: SUPPLIER_DATA.map(s => s.name.split(" ").slice(0,2).join(" ")),
      datasets: [{
        label: "On-Time Rate (%)",
        data: SUPPLIER_DATA.map(s => s.otr),
        backgroundColor: SUPPLIER_DATA.map(s => riskColor(s.risk)),
        borderRadius: 6,
        barPercentage: 0.55
      }]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        tooltip: {
          callbacks: {
            title: (items) => SUPPLIER_DATA[items[0].dataIndex]?.name || "",
            label: (item) => ` ${item.raw.toFixed(1)}% on-time delivery`
          }
        }
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 } } },
        y: {
          grid: { color: "#EEF1F6" },
          ticks: { font: { size: 9 }, callback: v => `${v}%` },
          min: 0, max: 100,
          title: { display: true, text: "On-Time %", font: { size: 9 } }
        }
      }
    }
  });
}

// ─────────────────────────────────────────────────────────────────────────────
// PAGE 6: OPTIMIZE
// ─────────────────────────────────────────────────────────────────────────────
function renderOptimizeCharts() {
  destroyChart("rop"); destroyChart("scenario");

  // Top 10 SKUs by ROP for the horizontal grouped bar chart
  const topSKUs = [...filteredSKUs].sort((a,b) => b.rop - a.rop).slice(0,10);

  const ctx1 = document.getElementById("ropChart").getContext("2d");
  charts.rop = new Chart(ctx1, {
    type: "bar",
    data: {
      labels: topSKUs.map(s => s.id),
      datasets: [
        {
          label: "Safety Stock",
          data: topSKUs.map(s => s.ss),
          backgroundColor: C.amber,
          borderRadius: 3,
          stack: "rop",
        },
        {
          label: "Lead-Time Demand",
          data: topSKUs.map(s => s.rop - s.ss),
          backgroundColor: C.blue,
          borderRadius: 3,
          stack: "rop",
        },
        {
          type: "scatter",
          label: "Current Inventory",
          data: topSKUs.map((s, i) => ({ x: i, y: s.invVal / 100 })),  // scaled proxy
          backgroundColor: C.red,
          pointRadius: 7,
          pointStyle: "triangle",
          showLine: false,
          yAxisID: "y",
          stack: undefined
        }
      ]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        legend: {
          display: true,
          labels: { font: { size: 9 }, boxWidth: 10 }
        },
        tooltip: {
          callbacks: {
            title: (items) => topSKUs[items[0].dataIndex]?.name || "",
          }
        }
      },
      scales: {
        x: { stacked: true, grid: { display: false }, ticks: { font: { size: 9 } } },
        y: { stacked: true, grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 } }, title: { display: true, text: "Units", font: { size: 9 } } }
      }
    }
  });

  // Scenario Analysis
  const ctx2 = document.getElementById("scenarioChart").getContext("2d");
  charts.scenario = new Chart(ctx2, {
    type: "bar",
    data: {
      labels: ["Stockout Rate (%)", "Overstock Capital (%)", "Avg Inv. Turnover"],
      datasets: [
        {
          label: "Base Case (Current)",
          data: [18.4, 35, 4.2],
          backgroundColor: C.red,
          borderRadius: 5,
          barPercentage: 0.55
        },
        {
          label: "Scenario 1: Improved ROP",
          data: [5.0, 28, 5.1],
          backgroundColor: C.teal,
          borderRadius: 5,
          barPercentage: 0.55
        },
        {
          label: "Scenario 2: + Supplier LT-25%",
          data: [3.5, 24, 5.6],
          backgroundColor: C.green,
          borderRadius: 5,
          barPercentage: 0.55
        }
      ]
    },
    options: {
      ...chartDefaults(),
      plugins: {
        ...chartDefaults().plugins,
        legend: {
          display: true,
          position: "bottom",
          labels: { font: { size: 9 }, boxWidth: 10 }
        }
      },
      scales: {
        x: { grid: { display: false }, ticks: { font: { size: 9 } } },
        y: { grid: { color: "#EEF1F6" }, ticks: { font: { size: 9 } } }
      }
    }
  });

  buildActionTable();
}

function buildActionTable() {
  const tbody = document.getElementById("actionTableBody");
  if (!tbody) return;
  tbody.innerHTML = ACTION_DATA.map(a => `
    <tr>
      <td><span class="badge ${a.priority === 'HIGH' ? 'badge-red' : a.priority === 'MEDIUM' ? 'badge-amber' : 'badge-green'}">${a.priority}</span></td>
      <td><strong>${a.sku}</strong></td>
      <td>${a.name}</td>
      <td>${a.situation}</td>
      <td>${a.cause}</td>
      <td>${a.action}</td>
    </tr>
  `).join("");
}

function buildTables() {
  buildHealthTable();
  buildSkuPerfTable();
  buildActionTable();
}

// ─────────────────────────────────────────────────────────────────────────────
// INIT
// ─────────────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  renderPageCharts("overview");
  buildTables();
});
