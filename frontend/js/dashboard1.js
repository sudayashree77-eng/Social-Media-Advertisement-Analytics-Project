/* Social Media Advertisement Analytics - Frontend Interactive Dashboard */

const chartRegistry = {};
let latestDashboardData = null;

const PALETTE = [
  "#2563eb",
  "#0ea5e9",
  "#10b981",
  "#f59e0b",
  "#ec4899",
  "#8b5cf6",
  "#14b8a6",
  "#ef4444",
  "#6366f1",
  "#84cc16",
  "#f97316",
  "#06b6d4",
  "#64748b",
];

function formatNumber(value) {
  return Number(value || 0).toLocaleString();
}

function buildFilterQueryParams() {
  const params = new URLSearchParams();
  params.set("gender", document.getElementById("filterGender").value);
  params.set("age_group", document.getElementById("filterAgeGroup").value);
  params.set("country", document.getElementById("filterCountry").value);
  params.set("location", document.getElementById("filterLocation").value.trim());
  params.set("interest", document.getElementById("filterInterest").value);
  params.set("search", document.getElementById("searchInput").value.trim());
  return params;
}

function renderChart(canvasId, config) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  if (chartRegistry[canvasId]) {
    chartRegistry[canvasId].destroy();
  }
  chartRegistry[canvasId] = new Chart(ctx, config);
}

async function initializeFilters() {
  const response = await fetch("/api/filters");
  if (!response.ok) {
    throw new Error("Failed to load filter options");
  }
  const filters = await response.json();

  const populateSelect = (elementId, items, formatter = (v) => v) => {
    const select = document.getElementById(elementId);
    items.forEach((item) => {
      const option = document.createElement("option");
      option.value = item;
      option.textContent = formatter(item);
      select.appendChild(option);
    });
  };

  populateSelect("filterGender", filters.genders);
  populateSelect("filterAgeGroup", filters.age_groups);
  populateSelect("filterCountry", filters.countries);
  populateSelect("filterInterest", filters.interests, (s) => s.charAt(0).toUpperCase() + s.slice(1));

  const datalist = document.getElementById("locationOptions");
  filters.top_locations.forEach((loc) => {
    const opt = document.createElement("option");
    opt.value = loc;
    datalist.appendChild(opt);
  });
}

function updateHeaderAndKPIs(data) {
  const info = data.dataset_info;
  const kpis = data.kpis;
  const baseRows = info.total_base_rows || 10000;
  const pctOfBase = baseRows ? ((kpis.total_users / baseRows) * 100).toFixed(1) : "0.0";

  document.getElementById("datasetInfoText").textContent =
    `Dataset: ${info.source} • ${formatNumber(info.filtered_rows)} / ${formatNumber(baseRows)} users active`;

  document.getElementById("kpiTotalUsers").textContent = formatNumber(kpis.total_users);
  document.getElementById("kpiTotalShare").textContent = `${pctOfBase}% of cleaned dataset`;

  const malePct = kpis.total_users ? ((kpis.male_users / kpis.total_users) * 100).toFixed(1) : "0.0";
  const femalePct = kpis.total_users ? ((kpis.female_users / kpis.total_users) * 100).toFixed(1) : "0.0";
  document.getElementById("kpiMaleUsers").textContent = formatNumber(kpis.male_users);
  document.getElementById("kpiMaleShare").textContent = `${malePct}% share (Other: ${formatNumber(kpis.other_users)})`;
  document.getElementById("kpiFemaleUsers").textContent = formatNumber(kpis.female_users);
  document.getElementById("kpiFemaleShare").textContent = `${femalePct}% share`;

  document.getElementById("kpiAvgAge").textContent = `${kpis.average_age} yrs`;
  document.getElementById("kpiCountries").textContent = formatNumber(kpis.num_countries);
  document.getElementById("kpiInterests").textContent = formatNumber(kpis.num_unique_interests);

  updateFilterSummaryText(kpis.total_users, baseRows);
}

function updateFilterSummaryText(activeCount, totalCount) {
  const activeLabels = [];
  const gender = document.getElementById("filterGender").value;
  const ag = document.getElementById("filterAgeGroup").value;
  const country = document.getElementById("filterCountry").value;
  const loc = document.getElementById("filterLocation").value.trim();
  const interest = document.getElementById("filterInterest").value;
  const search = document.getElementById("searchInput").value.trim();

  if (gender !== "all") activeLabels.push(`Gender: ${gender}`);
  if (ag !== "all") activeLabels.push(`Age: ${ag}`);
  if (country !== "all") activeLabels.push(`Country: ${country}`);
  if (loc) activeLabels.push(`Location: "${loc}"`);
  if (interest !== "all") activeLabels.push(`Interest: ${interest}`);
  if (search) activeLabels.push(`Search: "${search}"`);

  const summaryEl = document.getElementById("activeFilterSummary");
  summaryEl.textContent = activeLabels.length
    ? `Active Filters (${activeLabels.join(" | ")}) — ${formatNumber(activeCount)} matching users`
    : `Showing all ${formatNumber(totalCount)} cleaned user profiles`;
}

function updateAllCharts(charts) {
  // 1. Gender Distribution - Pie Chart
  renderChart("genderPieChart", {
    type: "pie",
    data: {
      labels: charts.gender_distribution.map((g) => `${g.label} (${g.pct}%)`),
      datasets: [
        {
          data: charts.gender_distribution.map((g) => g.count),
          backgroundColor: ["#2563eb", "#ec4899", "#8b5cf6"],
          borderColor: "#ffffff",
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      onClick: (_, elements) => {
        if (elements.length > 0) {
          const clicked = charts.gender_distribution[elements[0].index].label;
          document.getElementById("filterGender").value = clicked;
          refreshDashboard();
        }
      },
    },
  });

  // 2. Age-Group Distribution - Bar Chart
  renderChart("ageGroupBarChart", {
    type: "bar",
    data: {
      labels: charts.age_group_distribution.map((a) => a.age_group),
      datasets: [
        {
          label: "Users",
          data: charts.age_group_distribution.map((a) => a.count),
          backgroundColor: "#2563eb",
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true } },
    },
  });

  // 3. Gender vs Age Group - Stacked Bar Chart
  renderChart("genderAgeStackedChart", {
    type: "bar",
    data: {
      labels: charts.gender_vs_age_group.map((row) => row.age_group),
      datasets: [
        { label: "Male", data: charts.gender_vs_age_group.map((r) => r.Male), backgroundColor: "#2563eb" },
        { label: "Female", data: charts.gender_vs_age_group.map((r) => r.Female), backgroundColor: "#ec4899" },
        { label: "Other", data: charts.gender_vs_age_group.map((r) => r.Other), backgroundColor: "#8b5cf6" },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true } },
      plugins: { legend: { position: "top" } },
    },
  });

  // 4. Top Customer Interests - Horizontal Bar Chart
  renderChart("interestsHorizontalBarChart", {
    type: "bar",
    data: {
      labels: charts.top_interests.map((i) => i.interest),
      datasets: [
        {
          label: "Users with Interest",
          data: charts.top_interests.map((i) => i.count),
          backgroundColor: "#10b981",
          borderRadius: 5,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      onClick: (_, elements) => {
        if (elements.length > 0) {
          const clicked = charts.top_interests[elements[0].index].raw;
          document.getElementById("filterInterest").value = clicked;
          refreshDashboard();
        }
      },
    },
  });

  // 5. Customer Interest Distribution - Doughnut Chart
  renderChart("interestsDoughnutChart", {
    type: "doughnut",
    data: {
      labels: charts.interest_distribution.map((i) => `${i.interest} (${i.pct}%)`),
      datasets: [
        {
          data: charts.interest_distribution.map((i) => i.count),
          backgroundColor: PALETTE,
          borderColor: "#ffffff",
          borderWidth: 1.5,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "right", labels: { boxWidth: 12, font: { size: 11 } } } },
    },
  });

  // 6. Country-Wise User Distribution - Bar Chart
  renderChart("countryBarChart", {
    type: "bar",
    data: {
      labels: charts.country_distribution.map((c) => c.country),
      datasets: [
        {
          label: "Users",
          data: charts.country_distribution.map((c) => c.count),
          backgroundColor: "#0ea5e9",
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true } },
      onClick: (_, elements) => {
        if (elements.length > 0) {
          const clicked = charts.country_distribution[elements[0].index].country;
          document.getElementById("filterCountry").value = clicked;
          refreshDashboard();
        }
      },
    },
  });

  // 7. Country-Wise Geographic Distribution Map
  renderGeographicMap(charts.country_geo);
}

function renderGeographicMap(countryGeo) {
  const container = document.getElementById("geoMapContainer");
  const tooltip = document.getElementById("geoTooltip");
  const width = 760;
  const height = 380;

  // Equirectangular projection helper
  const project = (lon, lat) => ({
    x: ((lon + 180) / 360) * width,
    y: ((90 - lat) / 180) * height,
  });

  const maxCount = Math.max(...countryGeo.map((c) => c.count), 1);

  // Simplified continent landmass silhouettes for geographic context
  const continents = [
    "M85,60 L215,50 L245,105 L200,155 L155,175 L125,140 Z", // North America
    "M205,185 L270,195 L285,260 L245,335 L220,315 L200,240 Z", // South America
    "M345,55 L425,48 L435,105 L385,120 L345,105 Z", // Europe
    "M350,125 L430,125 L465,190 L435,280 L380,275 L350,195 Z", // Africa
    "M435,55 L645,55 L670,140 L595,185 L515,175 L445,125 Z", // Asia
    "M590,235 L680,235 L690,305 L615,310 Z", // Australia
  ];

  const continentPaths = continents
    .map((d) => `<path d="${d}" fill="#dbeafe" stroke="#93c5fd" stroke-width="1.2" />`)
    .join("");

  const bubbles = countryGeo
    .map((c) => {
      const { x, y } = project(c.lon, c.lat);
      const radius = 10 + Math.sqrt(c.count / maxCount) * 26;
      return `
        <g class="geo-node" data-country="${c.country}" data-count="${c.count}" data-pct="${c.pct}">
          <circle class="geo-bubble" cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${radius.toFixed(1)}"
                  fill="#2563eb" fill-opacity="0.72" stroke="#1d4ed8" stroke-width="2" />
          <text x="${x.toFixed(1)}" y="${(y + 4).toFixed(1)}" text-anchor="middle"
                fill="#ffffff" font-size="10" font-weight="700" pointer-events="none">${c.iso}</text>
        </g>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="xMidYMid meet" aria-label="Geographic User Map">
      <rect width="${width}" height="${height}" fill="#f0f9ff" />
      ${continentPaths}
      ${bubbles}
    </svg>
  `;

  container.querySelectorAll(".geo-node").forEach((node) => {
    node.addEventListener("mouseenter", (e) => {
      const { country, count, pct } = node.dataset;
      tooltip.hidden = false;
      tooltip.innerHTML = `<strong>${country}</strong><br/>Users: ${formatNumber(count)} (${pct}%)`;
      tooltip.style.left = `${e.clientX + 12}px`;
      tooltip.style.top = `${e.clientY + 12}px`;
    });
    node.addEventListener("mousemove", (e) => {
      tooltip.style.left = `${e.clientX + 12}px`;
      tooltip.style.top = `${e.clientY + 12}px`;
    });
    node.addEventListener("mouseleave", () => {
      tooltip.hidden = true;
    });
    node.addEventListener("click", () => {
      document.getElementById("filterCountry").value = node.dataset.country;
      tooltip.hidden = true;
      refreshDashboard();
    });
  });
}

function updateSegments(segments) {
  const grid = document.getElementById("segmentsGrid");
  if (!segments.length) {
    grid.innerHTML = "<p>No segments match the current filters.</p>";
    return;
  }
  grid.innerHTML = segments
    .map(
      (s) => `
      <div class="segment-tile">
        <h3>${s.segment}</h3>
        <strong>${formatNumber(s.count)}</strong>
        <span>${s.pct}% of active audience</span>
      </div>`
    )
    .join("");
}

function updateRecordsTable(records, totalMatches) {
  document.getElementById("recordsCountTag").textContent =
    `Showing ${records.length} of ${formatNumber(totalMatches)} matching records`;

  const tbody = document.querySelector("#recordsTable tbody");
  if (!records.length) {
    tbody.innerHTML = '<tr><td colspan="9">No matching records found.</td></tr>';
    return;
  }
  tbody.innerHTML = records
    .map(
      (r) => `
      <tr>
        <td>${r.record_id}</td>
        <td><code>${r.user_id}</code></td>
        <td>${r.user_gender}</td>
        <td>${r.user_age}</td>
        <td>${r.age_group}</td>
        <td>${r.country}</td>
        <td>${r.location}</td>
        <td>${r.interests}</td>
        <td>${r.customer_segment}</td>
      </tr>`
    )
    .join("");
}

async function refreshDashboard() {
  const params = buildFilterQueryParams();
  const response = await fetch(`/api/dashboard?${params.toString()}`);
  if (!response.ok) {
    throw new Error("Failed to fetch dashboard analytics");
  }
  const data = await response.json();
  latestDashboardData = data;

  updateHeaderAndKPIs(data);
  updateAllCharts(data.charts);
  updateSegments(data.segments);
  updateRecordsTable(data.records, data.kpis.total_users);
}

function debounce(fn, delayMs) {
  let timer = null;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delayMs);
  };
}

function setupEventListeners() {
  ["filterGender", "filterAgeGroup", "filterCountry", "filterInterest"].forEach((id) => {
    document.getElementById(id).addEventListener("change", refreshDashboard);
  });

  const debouncedRefresh = debounce(refreshDashboard, 250);
  document.getElementById("filterLocation").addEventListener("input", debouncedRefresh);
  document.getElementById("searchInput").addEventListener("input", debouncedRefresh);

  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    ["filterGender", "filterAgeGroup", "filterCountry", "filterInterest"].forEach((id) => {
      document.getElementById(id).value = "all";
    });
    document.getElementById("filterLocation").value = "";
    document.getElementById("searchInput").value = "";
    refreshDashboard();
  });

  document.getElementById("downloadCsvBtn").addEventListener("click", () => {
    const params = buildFilterQueryParams();
    window.location.href = `/api/export?${params.toString()}`;
  });

  document.getElementById("downloadReportBtn").addEventListener("click", () => {
    if (!latestDashboardData) return;
    const blob = new Blob([JSON.stringify(latestDashboardData, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "social_media_ad_analytics_report.json";
    a.click();
    URL.revokeObjectURL(url);
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  setupEventListeners();
  await initializeFilters();
  await refreshDashboard();
});
