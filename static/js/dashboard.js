/* Social Media Advertisement Analytics - Interactive Chart.js Dashboard */

const charts = {};
let filterOptions = null;

const COLORS = {
  blue: "#2563eb",
  sky: "#0ea5e9",
  emerald: "#10b981",
  amber: "#f59e0b",
  pink: "#ec4899",
  purple: "#8b5cf6",
  red: "#ef4444",
  slate: "#64748b",
};

function fmtNum(n) {
  return Number(n || 0).toLocaleString();
}

function getFilterParams() {
  const params = new URLSearchParams();
  params.set("country", document.getElementById("filterCountry").value);
  params.set("gender", document.getElementById("filterGender").value);
  params.set("age_group", document.getElementById("filterAgeGroup").value);
  params.set("interest", document.getElementById("filterInterest").value);
  params.set("segment", document.getElementById("filterSegment").value);
  params.set("exclude_minors", document.getElementById("filterExcludeMinors").checked ? "true" : "false");
  return params;
}

function renderOrUpdateChart(canvasId, config) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  if (charts[canvasId]) {
    charts[canvasId].destroy();
  }
  charts[canvasId] = new Chart(ctx, config);
}

async function loadFilters() {
  const res = await fetch("/api/filters");
  filterOptions = await res.json();

  const populateSelect = (elId, items, formatter = (x) => x) => {
    const sel = document.getElementById(elId);
    items.forEach((item) => {
      const opt = document.createElement("option");
      opt.value = item;
      opt.textContent = formatter(item);
      sel.appendChild(opt);
    });
  };

  populateSelect("filterCountry", filterOptions.countries);
  populateSelect("filterGender", filterOptions.genders);
  populateSelect("filterAgeGroup", filterOptions.age_groups);
  populateSelect("filterInterest", filterOptions.interests, (s) => s.charAt(0).toUpperCase() + s.slice(1));
  populateSelect("filterSegment", filterOptions.segments);

  initBuilderChips();
}

function initBuilderChips() {
  const buildChips = (containerId, items, formatter = (x) => x) => {
    const el = document.getElementById(containerId);
    el.innerHTML = "";
    items.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip-btn";
      btn.dataset.value = item;
      btn.textContent = formatter(item);
      btn.addEventListener("click", () => btn.classList.toggle("selected"));
      el.appendChild(btn);
    });
  };

  buildChips("builderCountries", filterOptions.countries);
  buildChips("builderGenders", filterOptions.genders);
  buildChips("builderAgeGroups", filterOptions.age_groups);
  buildChips("builderInterests", filterOptions.interests, (s) => s.charAt(0).toUpperCase() + s.slice(1));
}

function updateKPIs(kpis) {
  document.getElementById("kpiTotalUsers").textContent = fmtNum(kpis.total_users);
  document.getElementById("kpiShareBase").textContent = `${kpis.share_of_base_pct}% of total 10,000 base`;
  document.getElementById("kpiAvgAge").textContent = `${kpis.avg_age} / ${kpis.median_age} yrs`;
  document.getElementById("kpiTopAgeGroup").textContent = `Top cohort: ${kpis.top_age_group}`;
  document.getElementById("kpiTopCountry").textContent = kpis.top_country;
  document.getElementById("kpiUniqueIds").textContent = `${fmtNum(kpis.unique_user_ids)} unique user IDs`;
  document.getElementById("kpiTopInterest").textContent = kpis.top_interest;
  document.getElementById("kpiAvgInterests").textContent = `${kpis.avg_interests_per_user} avg interests/user`;
  document.getElementById("kpiMinorCount").textContent = fmtNum(kpis.minor_count);
  document.getElementById("kpiMinorPct").textContent = `${kpis.minor_pct}% of active selection`;
}

function updateDemographics(demo, totalUsers) {
  const labels = demo.age_groups.map((d) => d.age_group);
  renderOrUpdateChart("ageGenderChart", {
    type: "bar",
    data: {
      labels,
      datasets: [
        { label: "Male", data: demo.age_groups.map((d) => d.Male), backgroundColor: COLORS.blue },
        { label: "Female", data: demo.age_groups.map((d) => d.Female), backgroundColor: COLORS.pink },
        { label: "Other", data: demo.age_groups.map((d) => d.Other), backgroundColor: COLORS.purple },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { stacked: true }, y: { stacked: true, beginAtZero: true } },
    },
  });

  renderOrUpdateChart("genderChart", {
    type: "doughnut",
    data: {
      labels: demo.genders.map((g) => `${g.gender} (${g.pct}%)`),
      datasets: [
        {
          data: demo.genders.map((g) => g.count),
          backgroundColor: [COLORS.blue, COLORS.pink, COLORS.purple],
          borderWidth: 2,
          borderColor: "#fff",
        },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" } } },
  });

  const tbody = document.querySelector("#ageGroupTable tbody");
  tbody.innerHTML = demo.age_groups
    .map((r) => {
      const pct = totalUsers ? ((r.total / totalUsers) * 100).toFixed(1) : "0.0";
      return `<tr>
        <td><strong>${r.age_group}</strong></td>
        <td>${fmtNum(r.Male)}</td>
        <td>${fmtNum(r.Female)}</td>
        <td>${fmtNum(r.Other)}</td>
        <td><strong>${fmtNum(r.total)}</strong></td>
        <td>${pct}%</td>
      </tr>`;
    })
    .join("");
}

function updateGeography(geo) {
  renderOrUpdateChart("countryChart", {
    type: "bar",
    data: {
      labels: geo.countries.map((c) => c.country),
      datasets: [
        {
          label: "Users",
          data: geo.countries.map((c) => c.count),
          backgroundColor: COLORS.sky,
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
    },
  });

  renderOrUpdateChart("regionChart", {
    type: "doughnut",
    data: {
      labels: geo.macro_regions.map((r) => `${r.region} (${r.pct}%)`),
      datasets: [
        {
          data: geo.macro_regions.map((r) => r.count),
          backgroundColor: [COLORS.blue, COLORS.emerald, COLORS.amber, COLORS.purple],
          borderColor: "#fff",
          borderWidth: 2,
        },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" } } },
  });

  const tbody = document.querySelector("#countryTable tbody");
  tbody.innerHTML = geo.countries
    .map(
      (c) => `<tr>
      <td><strong>${c.country}</strong></td>
      <td>${c.macro_region}</td>
      <td>${fmtNum(c.count)}</td>
      <td>${c.pct}%</td>
      <td>${c.avg_age} yrs</td>
      <td>${c.minor_pct}%</td>
    </tr>`
    )
    .join("");
}

function updateInterests(interests) {
  renderOrUpdateChart("interestChart", {
    type: "bar",
    data: {
      labels: interests.frequencies.map((i) => i.interest),
      datasets: [
        {
          label: "Users",
          data: interests.frequencies.map((i) => i.count),
          backgroundColor: COLORS.emerald,
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
    },
  });

  renderOrUpdateChart("interestCountChart", {
    type: "bar",
    data: {
      labels: interests.interest_count_dist.map((x) => `${x.interest_count} Interest(s)`),
      datasets: [
        {
          label: "Users",
          data: interests.interest_count_dist.map((x) => x.users),
          backgroundColor: [COLORS.blue, COLORS.sky, COLORS.purple],
          borderRadius: 6,
        },
      ],
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } },
  });

  const tbody = document.querySelector("#cooccurrenceTable tbody");
  tbody.innerHTML = interests.top_cooccurrences
    .map(
      (p, idx) => `<tr>
      <td>#${idx + 1}</td>
      <td><strong>${p.pair}</strong></td>
      <td>${fmtNum(p.count)}</td>
      <td>${p.pct}%</td>
    </tr>`
    )
    .join("");
}

function updateSegments(segments, meta) {
  document.getElementById("selectedKBadge").textContent = `Selected K = ${meta.selected_k} | PCA Var: ${meta.pca_variance_explained_pct}%`;

  renderOrUpdateChart("segmentChart", {
    type: "bar",
    data: {
      labels: segments.map((s) => s.segment_name),
      datasets: [
        {
          label: "Filtered Users",
          data: segments.map((s) => s.filtered_count),
          backgroundColor: COLORS.blue,
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
    },
  });

  renderOrUpdateChart("modelEvalChart", {
    type: "line",
    data: {
      labels: meta.evaluation.map((e) => `K=${e.k}`),
      datasets: [
        {
          label: "Silhouette Score",
          data: meta.evaluation.map((e) => e.silhouette),
          borderColor: COLORS.emerald,
          backgroundColor: COLORS.emerald,
          yAxisID: "y",
          tension: 0.25,
        },
        {
          label: "Inertia",
          data: meta.evaluation.map((e) => e.inertia),
          borderColor: COLORS.amber,
          backgroundColor: COLORS.amber,
          yAxisID: "y1",
          tension: 0.25,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { type: "linear", position: "left", title: { display: true, text: "Silhouette" } },
        y1: { type: "linear", position: "right", grid: { drawOnChartArea: false }, title: { display: true, text: "Inertia" } },
      },
    },
  });

  const container = document.getElementById("personaCards");
  container.innerHTML = segments
    .map(
      (s) => `
    <article class="persona-card">
      <h3>${s.segment_name}</h3>
      <div class="persona-stats">
        <span class="pill">Active: ${fmtNum(s.filtered_count)} (${s.filtered_pct}%)</span>
        <span class="pill">Avg Age: ${s.mean_age}</span>
        <span class="pill">Top Cohort: ${s.dominant_age_group}</span>
        <span class="pill">Under-18: ${s.minor_pct}%</span>
      </div>
      <p style="font-size:0.86rem;margin:6px 0;">${s.summary}</p>
      <div style="font-size:0.83rem;color:#475569;margin-top:6px;">
        <strong>Top Lift Interests:</strong>
        ${s.top_interests.map((ti) => `${ti.interest} (${ti.adoption_pct}%, ${ti.lift}x)`).join(" · ")}
      </div>
      <div class="persona-playbook">
        <strong>Ad Playbook:</strong> ${s.playbook}
      </div>
    </article>`
    )
    .join("");
}

function updateAudit(audit) {
  const dq = audit.data_quality;
  const items = [
    { label: "Total Records Audited", val: fmtNum(audit.shape.rows), sub: `${audit.shape.columns} raw columns` },
    { label: "Missing / Empty Cells", val: fmtNum(dq.total_missing_cells), sub: "100% populated fields" },
    { label: "Age vs Age-Group Errors", val: fmtNum(dq.age_vs_age_group_mismatches), sub: "Zero classification mismatches" },
    { label: "User ID Collisions", val: fmtNum(dq.duplicate_user_id_values), sub: "Resolved via unique record_id" },
    { label: "Sci-Notation Risk IDs", val: fmtNum(dq.scientific_notation_risk_ids), sub: `e.g. ${dq.sample_sci_notation_ids.slice(0, 2).join(", ")} protected as str` },
    { label: "Under-18 Profiles Flagged", val: fmtNum(dq.under_18_minor_count), sub: `${dq.under_18_minor_pct}% compliance-gated` },
  ];
  document.getElementById("auditSummaryGrid").innerHTML = items
    .map(
      (i) => `<div class="audit-item">
        <span>${i.label}</span>
        <strong>${i.val}</strong>
        <small>${i.sub}</small>
      </div>`
    )
    .join("");
}

async function refreshDashboard() {
  const params = getFilterParams();
  const res = await fetch(`/api/dashboard?${params.toString()}`);
  const data = await res.json();
  updateKPIs(data.kpis);
  updateDemographics(data.demographics, data.kpis.total_users);
  updateGeography(data.geography);
  updateInterests(data.interests);
  updateSegments(data.segments, data.segment_meta);
  updateAudit(data.audit);
}

async function runAudienceBuilder() {
  const getSelected = (id) =>
    Array.from(document.querySelectorAll(`#${id} .chip-btn.selected`)).map((b) => b.dataset.value);

  const payload = {
    countries: getSelected("builderCountries"),
    genders: getSelected("builderGenders"),
    age_groups: getSelected("builderAgeGroups"),
    interests: getSelected("builderInterests"),
    interest_mode: document.getElementById("builderInterestMode").value,
    exclude_minors: document.getElementById("builderExcludeMinors").checked,
  };

  const res = await fetch("/api/audience-builder", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const result = await res.json();

  document.getElementById("simReachable").textContent = fmtNum(result.reachable_users);
  document.getElementById("simShare").textContent = `${result.share_of_total_pct}% of database | Avg Age ${result.avg_age} yrs`;
  document.getElementById("simRecommendation").textContent = result.recommendation;

  document.getElementById("simSegments").innerHTML = result.top_segments.length
    ? result.top_segments.map((s) => `<li>${s.segment_name}: <strong>${fmtNum(s.count)}</strong> (${s.pct}%)</li>`).join("")
    : "<li>None</li>";
  document.getElementById("simInterests").innerHTML = result.top_interests.length
    ? result.top_interests.map((i) => `<li>${i.interest}: <strong>${fmtNum(i.count)}</strong> (${i.pct}%)</li>`).join("")
    : "<li>None</li>";
  document.getElementById("simCountries").innerHTML = result.top_countries.length
    ? result.top_countries.map((c) => `<li>${c.country}: <strong>${fmtNum(c.count)}</strong> (${c.pct}%)</li>`).join("")
    : "<li>None</li>";
}

function setupTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
    });
  });
}

function setupEventListeners() {
  ["filterCountry", "filterGender", "filterAgeGroup", "filterInterest", "filterSegment", "filterExcludeMinors"].forEach(
    (id) => {
      document.getElementById(id).addEventListener("change", refreshDashboard);
    }
  );

  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    ["filterCountry", "filterGender", "filterAgeGroup", "filterInterest", "filterSegment"].forEach((id) => {
      document.getElementById(id).value = "all";
    });
    document.getElementById("filterExcludeMinors").checked = false;
    refreshDashboard();
  });

  document.getElementById("exportCsvBtn").addEventListener("click", () => {
    const params = getFilterParams();
    window.location.href = `/api/export?${params.toString()}`;
  });

  document.getElementById("builderRunBtn").addEventListener("click", runAudienceBuilder);
  document.getElementById("builderResetBtn").addEventListener("click", () => {
    document.querySelectorAll(".chip-btn.selected").forEach((b) => b.classList.remove("selected"));
    document.getElementById("builderExcludeMinors").checked = true;
    runAudienceBuilder();
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  setupTabs();
  setupEventListeners();
  await loadFilters();
  await refreshDashboard();
  await runAudienceBuilder();
});
