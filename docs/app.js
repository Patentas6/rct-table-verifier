(function () {
  "use strict";

  let demoData = null;
  let lastLiveAudit = { sourceName: "Sandbox Table", tables: [], findings: [] };

  function escapeHtml(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  // ---------- Tab Navigation ----------
  function switchTab(targetId) {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.target === targetId));
    document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === targetId));
    if (targetId === "panelLedger") loadLedgerOnce();
  }

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.target));
  });
  document.getElementById("jumpLedgerBtn")?.addEventListener("click", () => switchTab("panelLedger"));

  // ---------- Shared Table + Finding Renderer ----------
  function buildCellSeverityMap(findings) {
    const rank = { HARD_ERROR: 3, OCR_WARNING: 2, SOFT_CHECK: 1 };
    const map = new Map();
    for (const f of findings) {
      const r = rank[f.severity] || 0;
      if (!r || f.table_idx < 0) continue;
      const coords = [];
      if (f.row_idx >= 0 && f.col_idx >= 0) coords.push([f.table_idx, f.row_idx, f.col_idx]);
      if (f.also_row_idx >= 0 && f.col_idx >= 0) coords.push([f.table_idx, f.also_row_idx, f.col_idx]);
      if (f.row_idx >= 0 && f.also_col_idx >= 0) coords.push([f.table_idx, f.row_idx, f.also_col_idx]);
      for (const c of coords) {
        const key = c.join(":");
        const prev = map.get(key);
        if (!prev || r > (rank[prev] || 0)) map.set(key, f.severity);
      }
    }
    return map;
  }

  function renderFindingsAndTables(containerEl, tables, findings, maxTables = 10) {
    const rank = { HARD_ERROR: 3, OCR_WARNING: 2, SOFT_CHECK: 1 };
    const sorted = [...findings].sort((a, b) => (rank[b.severity] || 0) - (rank[a.severity] || 0));
    const hardCount = sorted.filter((f) => f.severity === "HARD_ERROR").length;
    const softCount = sorted.filter((f) => f.severity === "SOFT_CHECK").length;
    const cellMap = buildCellSeverityMap(sorted);

    let html = "";
    if (!tables.length) {
      containerEl.innerHTML = `<div class="clean-banner" style="background:#f1f5f9;border-color:#cbd5e1;color:#334155;">No structured tables loaded yet. Drop a file, click a preset, or look up a PMC ID above.</div>`;
      return;
    }

    if (sorted.length === 0) {
      html += `<div class="clean-banner" style="margin-bottom:16px;">PASS — Checked ${tables.length} table(s) deterministically in browser memory: 0 hard errors, 0 soft checks.</div>`;
    } else {
      html += `<div class="kpi-grid" style="margin-bottom:14px;">
        <div class="kpi-card"><div class="kpi-val crimson">${hardCount}</div><div class="kpi-lbl">Hard Errors</div></div>
        <div class="kpi-card"><div class="kpi-val amber">${softCount}</div><div class="kpi-lbl">Soft Checks</div></div>
        <div class="kpi-card"><div class="kpi-val">${tables.length}</div><div class="kpi-lbl">Tables Checked</div></div>
      </div><div class="finding-list">`;
      for (const f of sorted) {
        const cls = escapeHtml(f.severity.toLowerCase());
        html += `<div class="finding-card ${cls}">
          <div class="finding-head">
            <span class="sev-badge ${cls}">${escapeHtml(f.severity)}</span>
            <code>${escapeHtml(f.check_id)}</code>
            <span class="muted">Table ${(f.table_idx ?? 0) + 1} · Row: <strong>${escapeHtml(f.row_label)}</strong> · Col: <strong>${escapeHtml(f.col_label)}</strong></span>
          </div>
          <div><code>${escapeHtml(f.cell_value)}</code> — ${escapeHtml(f.detail)}</div>
        </div>`;
      }
      html += `</div>`;
    }

    const shown = tables.slice(0, maxTables);
    for (const tbl of shown) {
      const cap = tbl.caption ? `${tbl.label}: ${tbl.caption}` : (tbl.label || `Table ${(tbl.table_idx ?? 0) + 1}`);
      html += `<div class="card" style="padding:16px;">
        <div style="font-weight:700;margin-bottom:10px;">${escapeHtml(cap)} <span style="font-weight:400;color:#64748b;font-size:0.84rem;">(${tbl.rows.length} rows)</span></div>
        <div class="table-scroll"><table class="audit-table"><thead><tr>`;
      for (const h of tbl.headers) html += `<th>${escapeHtml(h)}</th>`;
      html += `</tr></thead><tbody>`;
      tbl.rows.forEach((row, ri) => {
        html += `<tr>`;
        tbl.headers.forEach((_, ci) => {
          const sev = cellMap.get(`${tbl.table_idx ?? 0}:${ri}:${ci}`) || "";
          const cls = sev ? ` class="cell-${escapeHtml(sev.toLowerCase())}"` : "";
          html += `<td${cls}>${escapeHtml(row[ci] ?? "")}</td>`;
        });
        html += `</tr>`;
      });
      html += `</tbody></table></div></div>`;
    }
    if (tables.length > maxTables) {
      html += `<p class="status-line">Showing first ${maxTables} of ${tables.length} tables. Download the HTML report to inspect all ${tables.length} tables.</p>`;
    }
    containerEl.innerHTML = html;
  }

  // ---------- View 1: Verified Real-Trial Showcase ----------
  function renderBenchmarkKPIs(bm) {
    const kpiEl = document.getElementById("benchmarkKpis");
    kpiEl.innerHTML = `
      <div class="kpi-card"><div class="kpi-val">${bm.total_rcts}</div><div class="kpi-lbl">Validated RCTs (${bm.total_tables} tables)</div></div>
      <div class="kpi-card"><div class="kpi-val crimson">${bm.hard_error_papers} (${bm.hard_error_rate_pct}%)</div><div class="kpi-lbl">Papers w/ Hard Errors</div></div>
      <div class="kpi-card"><div class="kpi-val emerald">${bm.visually_confirmed}</div><div class="kpi-lbl">Targeted Visually Verified</div></div>
      <div class="kpi-card"><div class="kpi-val amber">${bm.registry_flag_papers} (${bm.registry_flag_rate_pct}%)</div><div class="kpi-lbl">ClinicalTrials.gov Flags</div></div>
    `;
  }

  function selectShowcaseTrial(idx) {
    const trial = demoData.showcase_trials[idx];
    document.querySelectorAll(".trial-card").forEach((c, i) => c.classList.toggle("active", i === idx));
    const headerEl = document.getElementById("showcaseDetailHeader");
    const doiLink = trial.doi ? `<a href="https://doi.org/${encodeURIComponent(trial.doi)}" target="_blank" rel="noopener">DOI: ${escapeHtml(trial.doi)}</a>` : "";
    headerEl.innerHTML = `
      <h2 style="margin:0 0 6px;font-size:1.22rem;">${escapeHtml(trial.pmcid)} — ${escapeHtml(trial.title)}</h2>
      <div class="meta-bar">
        <span><strong>Cohort:</strong> ${escapeHtml(trial.cohort)}</span>
        <span><strong>Journal:</strong> ${escapeHtml(trial.journal)} (${escapeHtml(trial.pub_year)})</span>
        <span><strong>NCT:</strong> ${escapeHtml(trial.primary_nct || "N/A")}</span>
        <a href="${escapeHtml(trial.pmc_url)}" target="_blank" rel="noopener">Open PubMed Central</a>
        ${doiLink}
      </div>
    `;
    const bodyEl = document.getElementById("showcaseDetailBody");
    const allFindings = trial.tables.flatMap((t) => t.findings || []);
    renderFindingsAndTables(bodyEl, trial.tables, allFindings, 5);
  }

  fetch("./demo_data.json")
    .then((r) => {
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return r.json();
    })
    .then((data) => {
      demoData = data;
      renderBenchmarkKPIs(data.benchmark);
      const grid = document.getElementById("showcaseGrid");
      grid.innerHTML = data.showcase_trials
        .map(
          (t, i) => `<button type="button" class="trial-card${i === 0 ? " active" : ""}" data-idx="${i}">
            <div class="trial-top">
              <span class="cohort-tag">${escapeHtml(t.pmcid)} · ${escapeHtml(t.cohort)}</span>
              <span class="err-chip">${t.hard_error_count} HARD_ERROR</span>
            </div>
            <div class="trial-highlight">${escapeHtml(t.highlight)}</div>
          </button>`
        )
        .join("");
      grid.querySelectorAll(".trial-card").forEach((btn) => {
        btn.addEventListener("click", () => selectShowcaseTrial(Number(btn.dataset.idx)));
      });
      selectShowcaseTrial(0);
      if (data.registry_integrity) renderRegistryTab(data.registry_integrity);
    })
    .catch((err) => {
      document.getElementById("showcaseDetailBody").innerHTML = `<div class="finding-card hard_error">Failed to load <code>demo_data.json</code>: ${escapeHtml(err.message)}</div>`;
    });

  // ---------- View 3: Registration & Outcome Integrity (279 RCTs) + Live NCT Checker ----------
  function renderRegistryTab(ri) {
    const cb = ri.combined;
    document.getElementById("registryKpis").innerHTML = `
      <div class="kpi-card"><div class="kpi-val crimson">${cb.non_prospective} (${cb.non_prospective_pct}%)</div><div class="kpi-lbl">Non-Prospective Reg (${cb.after_completion} After Completion)</div></div>
      <div class="kpi-card"><div class="kpi-val amber">${cb.completed_missing_results} (${cb.completed_missing_results_pct}%)</div><div class="kpi-lbl">Completed &gt;12m Without Results</div></div>
      <div class="kpi-card"><div class="kpi-val amber">${cb.results_late} Late / ${cb.results_on_time} On-Time</div><div class="kpi-lbl">Posted Results (FDAAA 12-Mo Benchmark)</div></div>
      <div class="kpi-card"><div class="kpi-val">${cb.protocol_vs_results_mismatch} / ${cb.primary_outcome_missing_from_paper}</div><div class="kpi-lbl">Proto-vs-Results / Paper Outcome Gaps</div></div>
    `;

    let tblHtml = `<table class="audit-table"><thead><tr>
      <th>Cohort</th><th>RCTs (NCTs)</th><th>Prospective</th><th>Retrospective</th><th>After Completion</th>
      <th>Results &le;395d</th><th>Results Late (&gt;395d)</th><th>Completed &gt;12m No Results</th><th>Outcome Missing in Paper</th>
    </tr></thead><tbody>`;
    for (const co of ri.cohorts) {
      tblHtml += `<tr>
        <td><strong>${escapeHtml(co.name)}</strong></td>
        <td class="mono">${co.rcts} (${co.unique_ncts})</td>
        <td class="mono">${co.prospective}</td>
        <td class="mono">${co.retrospective}</td>
        <td class="mono"><strong>${co.after_completion}</strong></td>
        <td class="mono">${co.results_on_time}</td>
        <td class="mono">${co.results_late}</td>
        <td class="mono">${co.completed_missing_results}</td>
        <td class="mono">${co.primary_outcome_missing_from_paper}</td>
      </tr>`;
    }
    tblHtml += `<tr style="background:#f8fafc;font-weight:700;">
      <td>Combined Total</td>
      <td class="mono">${cb.rcts} (${cb.unique_ncts_sum})</td>
      <td class="mono">${cb.prospective}</td>
      <td class="mono">${cb.retrospective}</td>
      <td class="mono" style="color:#dc2626;">${cb.after_completion}</td>
      <td class="mono">${cb.results_on_time}</td>
      <td class="mono">${cb.results_late}</td>
      <td class="mono">${cb.completed_missing_results}</td>
      <td class="mono">${cb.primary_outcome_missing_from_paper}</td>
    </tr></tbody></table>`;
    document.getElementById("registryCohortTableWrap").innerHTML = tblHtml;

    const exGroups = [
      { key: "registered_after_completion", label: "Registered After Primary Completion", cls: "hard_error" },
      { key: "late_results_reporting", label: "Late Results Submission (>395 Days)", cls: "soft_check" },
      { key: "primary_outcome_missing_from_paper", label: "Registered Primary Outcome Absent in Abstract & <25% Full Text", cls: "soft_check" }
    ];
    let exHtml = `<div class="finding-list">`;
    for (const g of exGroups) {
      for (const it of (ri.examples[g.key] || []).slice(0, 2)) {
        exHtml += `<div class="finding-card ${g.cls}">
          <div class="finding-head">
            <span class="sev-badge ${g.cls}">${escapeHtml(g.label)}</span>
            <code>${escapeHtml(it.pmcid)} / ${escapeHtml(it.nct)}</code>
            <span class="muted">${escapeHtml(it.journal)} (${escapeHtml(it.pub_year)})</span>
          </div>
          <div><code>${escapeHtml(it.cell_value)}</code> — ${escapeHtml(it.detail)}</div>
        </div>`;
      }
    }
    exHtml += `</div>`;
    document.getElementById("registryExamplesWrap").innerHTML = exHtml;
  }

  function parseIsoUtc(raw) {
    const s = String(raw || "").trim().slice(0, 10);
    if (/^\d{4}-\d{2}-\d{2}$/.test(s)) return { dt: new Date(s + "T00:00:00Z"), monthOnly: false };
    if (/^\d{4}-\d{2}$/.test(s.slice(0, 7))) return { dt: new Date(s.slice(0, 7) + "-01T00:00:00Z"), monthOnly: true };
    return { dt: null, monthOnly: false };
  }

  function daysBetween(a, b) {
    return Math.round((a.getTime() - b.getTime()) / 86400000);
  }

  function normOutcomeTokens(txt) {
    const stop = new Set(["the","of","from","to","at","in","on","with","by","for","and","or","as","per","an","change","score","baseline","week","weeks","month","months","day","days","year","years","participants","subjects","patients","number","percentage","percent","mean","total","average"]);
    const words = String(txt || "").toLowerCase().match(/[a-z0-9]{2,}/g) || [];
    const core = new Set(words.filter((w) => !stop.has(w)));
    return core.size ? core : new Set(words);
  }

  function jaccardSets(a, b) {
    if (!a.size || !b.size) return 0;
    let inter = 0;
    for (const x of a) if (b.has(x)) inter++;
    return inter / (a.size + b.size - inter);
  }

  async function runLiveNctCheck(rawNct) {
    const nct = String(rawNct || "").trim().toUpperCase();
    const statusEl = document.getElementById("nctStatus");
    const outEl = document.getElementById("nctResults");
    if (!/^NCT\d{8}$/.test(nct)) {
      statusEl.textContent = "Enter a valid NCT identifier (for example, NCT03350620).";
      return;
    }
    statusEl.textContent = `Fetching official ClinicalTrials.gov API v2 record for ${nct}...`;
    try {
      const resp = await fetch(`https://clinicaltrials.gov/api/v2/studies/${encodeURIComponent(nct)}`);
      if (!resp.ok) throw new Error(`ClinicalTrials.gov returned HTTP ${resp.status}.`);
      const data = await resp.json();
      const proto = data.protocolSection || {};
      const sm = proto.statusModule || {};
      const sponsor = proto.sponsorCollaboratorsModule?.leadSponsor?.name || "Unknown sponsor";
      const briefTitle = proto.identificationModule?.briefTitle || nct;
      const overallStatus = sm.overallStatus || "Unknown";
      const startStr = sm.startDateStruct?.date || "";
      const pcompStr = sm.primaryCompletionDateStruct?.date || "";
      const firstSubStr = sm.studyFirstSubmitDate || sm.studyFirstPostDateStruct?.date || "";
      const resSubStr = sm.resultsFirstSubmitDate || sm.resultsFirstPostDateStruct?.date || "";
      const hasResults = Boolean(data.hasResults);

      const subP = parseIsoUtc(firstSubStr), startP = parseIsoUtc(startStr), pcompP = parseIsoUtc(pcompStr), resP = parseIsoUtc(resSubStr);
      const flags = [];

      const graceComp = (subP.monthOnly || pcompP.monthOnly) ? 60 : 30;
      const graceStart = (subP.monthOnly || startP.monthOnly) ? 60 : 30;
      let regStatusText = "Insufficient dates";
      if (subP.dt && pcompP.dt && daysBetween(subP.dt, pcompP.dt) > graceComp) {
        const d = daysBetween(subP.dt, pcompP.dt);
        regStatusText = `Registered ${d}d AFTER primary completion`;
        flags.push({ cls: "hard_error", tag: "registered_after_completion", msg: `First submitted ${firstSubStr}, which is ${d} days after primary completion (${pcompStr}).` });
      } else if (subP.dt && startP.dt) {
        const d = daysBetween(subP.dt, startP.dt);
        if (d > graceStart) {
          regStatusText = `Retrospective (+${d}d past start)`;
          flags.push({ cls: "soft_check", tag: "retrospective_registration", msg: `First submitted ${firstSubStr}, ${d} days after study start (${startStr}).` });
        } else {
          regStatusText = `Prospective (${d <= 0 ? Math.abs(d) + "d before start" : "+" + d + "d within grace"})`;
        }
      }

      let resStatusText = "Not posted yet";
      if (hasResults && resP.dt && pcompP.dt) {
        const d = daysBetween(resP.dt, pcompP.dt);
        if (d > 395) {
          resStatusText = `Posted late (${d}d after completion)`;
          flags.push({ cls: "soft_check", tag: "late_results_reporting", msg: `Results first submitted ${resSubStr} (${d} days after ${pcompStr}; FDAAA benchmark <=395d).` });
        } else {
          resStatusText = `Posted on time (${d}d after completion)`;
        }
      } else if (overallStatus === "COMPLETED" && !hasResults && pcompP.dt && daysBetween(new Date(), pcompP.dt) > 365) {
        const d = daysBetween(new Date(), pcompP.dt);
        resStatusText = `OVERDUE (${d}d past completion, hasResults=false)`;
        flags.push({ cls: "soft_check", tag: "completed_without_posted_results", msg: `Marked COMPLETED (${pcompStr}) with no posted results after >12 months.` });
      }

      const protoPrim = (proto.outcomesModule?.primaryOutcomes || []).filter((o) => (o.measure || "").trim());
      const resPrim = (data.resultsSection?.outcomeMeasuresModule?.outcomeMeasures || []).filter((o) => o.type === "PRIMARY" && (o.title || "").trim());
      if (hasResults && protoPrim.length && resPrim.length) {
        if (protoPrim.length !== resPrim.length) {
          flags.push({ cls: "hard_error", tag: "protocol_vs_results_outcome_mismatch", msg: `Protocol lists ${protoPrim.length} primary outcome(s) vs ${resPrim.length} posted results PRIMARY measure(s).` });
        } else {
          const resSets = resPrim.map((r) => normOutcomeTokens(r.title));
          for (const po of protoPrim) {
            const jMax = Math.max(...resSets.map((rs) => jaccardSets(normOutcomeTokens(po.measure), rs)), 0);
            if (jMax < 0.4) {
              flags.push({ cls: "soft_check", tag: "protocol_vs_results_outcome_mismatch", msg: `Low token overlap (Jaccard ${jMax.toFixed(2)}) between protocol outcome "${po.measure.slice(0, 80)}" and posted PRIMARY result titles.` });
              break;
            }
          }
        }
      }

      statusEl.textContent = `Verified ${nct} from official ClinicalTrials.gov API v2 (${overallStatus}).`;
      let html = `<div style="margin-bottom:10px;"><strong>${escapeHtml(briefTitle)}</strong><div class="meta-bar">
        <span><strong>Sponsor:</strong> ${escapeHtml(sponsor)}</span>
        <span><strong>Status:</strong> ${escapeHtml(overallStatus)}</span>
        <span><strong>Registration:</strong> ${escapeHtml(regStatusText)}</span>
        <span><strong>Results:</strong> ${escapeHtml(resStatusText)}</span>
        <a href="https://clinicaltrials.gov/study/${encodeURIComponent(nct)}" target="_blank" rel="noopener">Open ClinicalTrials.gov</a>
      </div></div>`;

      if (!flags.length) {
        html += `<div class="clean-banner" style="margin-bottom:12px;">PASS — Prospective registration, timely reporting, and consistent primary outcomes.</div>`;
      } else {
        html += `<div class="finding-list">` + flags.map((fl) => `<div class="finding-card ${fl.cls}">
          <div class="finding-head"><span class="sev-badge ${fl.cls}">REGISTRY_FLAG</span> <code>${escapeHtml(fl.tag)}</code></div>
          <div>${escapeHtml(fl.msg)}</div></div>`).join("") + `</div>`;
      }

      html += `<div style="font-size:0.86rem;"><strong>Registered Primary Outcomes (${protoPrim.length}):</strong><ul>` +
        (protoPrim.length ? protoPrim.map((o) => `<li>${escapeHtml(o.measure)} ${o.timeFrame ? `<span class="muted">(${escapeHtml(o.timeFrame)})</span>` : ""}</li>`).join("") : "<li>None listed</li>") +
        `</ul></div>`;
      outEl.innerHTML = html;
    } catch (err) {
      statusEl.textContent = `ClinicalTrials.gov lookup notice: ${err.message}`;
      outEl.innerHTML = "";
    }
  }

  document.getElementById("nctLookupBtn")?.addEventListener("click", () => runLiveNctCheck(document.getElementById("nctInput").value));
  document.querySelectorAll(".nct-preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("nctInput").value = btn.dataset.nct;
      runLiveNctCheck(btn.dataset.nct);
    });
  });

  // ---------- View 4: All-of-Medicine 1,000+ RCT Searchable Public Ledger ----------
  let ledgerData = null;
  let ledgerLoading = false;
  let ledgerFilter = "all";
  let ledgerPage = 1;
  const LEDGER_PAGE_SIZE = 50;

  function loadLedgerOnce() {
    if (ledgerData || ledgerLoading) return;
    ledgerLoading = true;
    fetch("./ledger_1000.json")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((data) => {
        ledgerData = data;
        ledgerLoading = false;
        renderLedgerKPIs(data.summary);
        renderLedgerRows();
      })
      .catch((err) => {
        ledgerLoading = false;
        document.getElementById("ledgerTableWrap").innerHTML = `<div class="finding-card hard_error">Failed to load <code>ledger_1000.json</code>: ${escapeHtml(err.message)}</div>`;
      });
  }

  function renderLedgerKPIs(s) {
    document.getElementById("ledgerKpis").innerHTML = `
      <div class="kpi-card"><div class="kpi-val">${s.total_rcts}</div><div class="kpi-lbl">Validated RCTs (${s.total_tables} tables)</div></div>
      <div class="kpi-card"><div class="kpi-val">${s.unique_journals} / ${s.unique_ncts}</div><div class="kpi-lbl">Journals / Unique NCTs</div></div>
      <div class="kpi-card"><div class="kpi-val crimson">${s.hard_error_papers} (${s.hard_error_rate_pct}%)</div><div class="kpi-lbl">Automated Hard-Error Flags</div></div>
      <div class="kpi-card"><div class="kpi-val amber">${s.non_prospective} (${s.non_prospective_pct}%)</div><div class="kpi-lbl">Non-Prospective (${s.after_completion} After Comp.)</div></div>
      <div class="kpi-card"><div class="kpi-val amber">${s.completed_missing_results} / ${s.results_late}</div><div class="kpi-lbl">Overdue &gt;12m / Late Results</div></div>
    `;
  }

  function getFilteredLedgerRows() {
    if (!ledgerData) return [];
    const q = (document.getElementById("ledgerSearchInput")?.value || "").trim().toLowerCase();
    return ledgerData.rows.filter((r) => {
      if (ledgerFilter === "hard_error" && !(r.hard_n > 0)) return false;
      if (ledgerFilter === "after_completion" && r.reg_timing !== "after_completion") return false;
      if (ledgerFilter === "retrospective" && r.reg_timing !== "retrospective") return false;
      if (ledgerFilter === "overdue" && r.res_status !== "overdue") return false;
      if (ledgerFilter === "late" && r.res_status !== "late") return false;
      if (ledgerFilter === "po_missing" && !r.po_missing) return false;
      if (q) {
        const hay = `${r.pmcid} ${r.nct} ${r.journal} ${r.title}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function renderLedgerRows() {
    if (!ledgerData) return;
    const filtered = getFilteredLedgerRows();
    const totalPages = Math.max(1, Math.ceil(filtered.length / LEDGER_PAGE_SIZE));
    if (ledgerPage > totalPages) ledgerPage = totalPages;
    if (ledgerPage < 1) ledgerPage = 1;
    const start = (ledgerPage - 1) * LEDGER_PAGE_SIZE;
    const slice = filtered.slice(start, start + LEDGER_PAGE_SIZE);

    document.getElementById("ledgerMatchCount").textContent = `${filtered.length} / ${ledgerData.rows.length} RCTs`;
    document.getElementById("ledgerPageInfo").textContent = `Page ${ledgerPage} of ${totalPages}`;
    document.getElementById("ledgerPrevBtn").disabled = ledgerPage <= 1;
    document.getElementById("ledgerNextBtn").disabled = ledgerPage >= totalPages;

    const timingLabel = (r) => {
      if (r.reg_timing === "after_completion") return `<span class="sev-badge hard_error">After Comp.</span>`;
      if (r.reg_timing === "retrospective") return `<span class="sev-badge soft_check">Retro (+${r.reg_delay ?? "?"}d)</span>`;
      if (r.reg_timing === "prospective") return `<span class="sev-badge clean">Prospective</span>`;
      return `<span class="muted">Unknown</span>`;
    };

    const resLabel = (r) => {
      if (r.res_status === "overdue") return `<span class="sev-badge soft_check">Overdue &gt;12m</span>`;
      if (r.res_status === "late") return `<span class="sev-badge soft_check">Late (+${r.res_delay ?? "?"}d)</span>`;
      if (r.res_status === "on_time") return `<span class="sev-badge clean">On Time</span>`;
      if (r.res_status === "unknown_status") return `<span class="muted">UNKNOWN</span>`;
      return `<span class="muted">Active/&lt;12m</span>`;
    };

    let html = `<table class="audit-table"><thead><tr>
      <th>PMCID</th><th>NCT</th><th>Journal (Year)</th><th>Title</th><th>Tbl</th><th>Hard Flags</th><th>Reg. Timing</th><th>Results</th><th>Inspect Live</th>
    </tr></thead><tbody>`;
    if (!slice.length) {
      html += `<tr><td colspan="9" style="text-align:center;padding:18px;color:#475569;">No trials match the current filter/search.</td></tr>`;
    } else {
      for (const r of slice) {
        const hardBadge = r.hard_n > 0
          ? `<span class="sev-badge hard_error">${r.hard_n}</span> <span class="mono" style="font-size:0.75rem;">${escapeHtml(r.hard_ids.slice(0, 2).join(", "))}</span>`
          : `<span class="muted">0</span>`;
        html += `<tr>
          <td class="mono"><a href="https://pmc.ncbi.nlm.nih.gov/articles/${encodeURIComponent(r.pmcid)}/" target="_blank" rel="noopener">${escapeHtml(r.pmcid)}</a></td>
          <td class="mono"><a href="https://clinicaltrials.gov/study/${encodeURIComponent(r.nct)}" target="_blank" rel="noopener">${escapeHtml(r.nct)}</a></td>
          <td>${escapeHtml(r.journal)} <span class="muted">(${escapeHtml(r.year)})</span></td>
          <td style="max-width:300px;">${escapeHtml(r.title)}</td>
          <td class="mono">${r.tables}</td>
          <td>${hardBadge}</td>
          <td>${timingLabel(r)}</td>
          <td>${resLabel(r)}${r.po_missing ? ' <span class="sev-badge hard_error">PO Gap</span>' : ""}</td>
          <td><div style="display:flex;gap:4px;">
            <button type="button" class="mini-btn ledger-xml-btn" data-pmcid="${escapeHtml(r.pmcid)}">Check XML</button>
            <button type="button" class="mini-btn ledger-nct-btn" data-nct="${escapeHtml(r.nct)}">Check NCT</button>
          </div></td>
        </tr>`;
      }
    }
    html += `</tbody></table>`;
    const wrap = document.getElementById("ledgerTableWrap");
    wrap.innerHTML = html;

    wrap.querySelectorAll(".ledger-xml-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        switchTab("panelChecker");
        document.getElementById("pmcInput").value = btn.dataset.pmcid;
        document.getElementById("pmcLookupBtn").click();
      });
    });
    wrap.querySelectorAll(".ledger-nct-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        switchTab("panelRegistry");
        document.getElementById("nctInput").value = btn.dataset.nct;
        runLiveNctCheck(btn.dataset.nct);
      });
    });
  }

  document.getElementById("ledgerSearchInput")?.addEventListener("input", () => {
    ledgerPage = 1;
    renderLedgerRows();
  });
  document.querySelectorAll(".ledger-filter-btn[data-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".ledger-filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      ledgerFilter = btn.dataset.filter;
      ledgerPage = 1;
      renderLedgerRows();
    });
  });
  document.getElementById("ledgerPrevBtn")?.addEventListener("click", () => {
    ledgerPage--;
    renderLedgerRows();
  });
  document.getElementById("ledgerNextBtn")?.addEventListener("click", () => {
    ledgerPage++;
    renderLedgerRows();
  });

  // ---------- View 2: Live Sandbox Presets & Parsers ----------
  const PRESETS = {
    clean: [
      "Characteristic\tDrug (N = 100)\tPlacebo (N = 100)\tTotal (N = 200)\tp value",
      "Age, years (mean ± SD)\t68.4 ± 7.2\t67.8 ± 7.5\t68.1 ± 7.35\t0.56",
      "Female sex, n (%)\t54 (54.0)\t51 (51.0)\t105 (52.5)\t0.67",
      "Systolic BP (mmHg)\t132.4 ± 14.1\t131.8 ± 13.5\t132.1 ± 13.8\t0.76",
      "Diastolic BP (mmHg)\t78.2 ± 9.4\t77.9 ± 9.1\t78.0 ± 9.25\t0.82",
      "Primary diff (95% CI)\t-2.1 (-3.4 to -0.8)\t—\t—\t0.002"
    ].join("\n"),
    bp_swap: [
      "Baseline Vital Sign\tTreatment (N = 100)\tPlacebo (N = 100)\tp value",
      "Age, years (mean ± SD)\t68.4 ± 7.2\t67.8 ± 7.5\t0.56",
      "Systolic BP (mmHg)\t76.4 ± 9.1\t77.9 ± 8.8\t0.41",
      "Diastolic BP (mmHg)\t126.2 ± 13.4\t124.8 ± 12.9\t0.62"
    ].join("\n"),
    arm_sum: [
      "Characteristic\tArm A (N = 108)\tArm B (N = 95)\tAll patients (N = 203)",
      "Prior ponatinib, n (%)\t1 (0.9)\t1 (1.1)\t1 (0.5)",
      "Completed follow-up, n (%)\t98 (90.7)\t88 (92.6)\t186 (91.6)"
    ].join("\n"),
    outside_ci: [
      "Outcome Measure\tIntervention diff Mean (95% CI)\tp value",
      "Speech rate (syllables/s)\t0.05 (0.08–0.18)\t0.481",
      "Gait velocity (m/s)\t0.14 (0.03–0.25)\t0.012"
    ].join("\n"),
    overflow: [
      "Sex Breakdown\tSubgroup 1 (N = 40)\tSubgroup 3 (N = 71)",
      "Male, n (%)\t19 (47.5)\t39 (52.7)",
      "Female, n (%)\t21 (52.5)\t35 (47.3)"
    ].join("\n")
  };

  function parseDelimitedText(txt, label = "Pasted Table") {
    const lines = txt.split(/\r?\n/).map((l) => l.trimEnd()).filter((l) => l.trim().length > 0);
    if (lines.length < 2) return [];
    const sep = lines[0].includes("\t") ? "\t" : ",";
    const parseLine = (line) => {
      if (sep === "\t") return line.split("\t").map((s) => s.trim());
      const out = [];
      let cur = "", inQ = false;
      for (let i = 0; i < line.length; i++) {
        const ch = line[i];
        if (ch === '"') { inQ = !inQ; continue; }
        if (ch === "," && !inQ) { out.push(cur.trim()); cur = ""; continue; }
        cur += ch;
      }
      out.push(cur.trim());
      return out;
    };
    const headers = parseLine(lines[0]);
    const rows = lines.slice(1).map((l) => {
      const r = parseLine(l);
      while (r.length < headers.length) r.push("");
      return r.slice(0, headers.length);
    });
    return [{ table_idx: 0, label, caption: "Client-side parsed table", headers, rows }];
  }

  function parseJatsXmlString(xmlString) {
    const doc = new DOMParser().parseFromString(xmlString, "text/xml");
    const parserErr = doc.querySelector("parsererror");
    if (parserErr) throw new Error("Invalid XML document.");
    const wraps = [...doc.querySelectorAll("table-wrap")];
    const tables = [];
    wraps.forEach((tw, idx) => {
      const label = tw.querySelector(":scope > label")?.textContent?.trim() || `Table ${idx + 1}`;
      const caption = tw.querySelector(":scope > caption")?.textContent?.trim() || "";
      const tbl = tw.querySelector("table");
      if (!tbl) return;
      const expand = (trList, replicateColspan) => {
        const grid = [];
        trList.forEach((tr, ri) => {
          while (grid.length <= ri) grid.push([]);
          let ci = 0;
          [...tr.children].filter((el) => el.tagName === "th" || el.tagName === "td").forEach((cell) => {
            while (ci < grid[ri].length && grid[ri][ci] !== undefined) ci++;
            const clone = cell.cloneNode(true);
            clone.querySelectorAll('xref[ref-type="table-fn"]').forEach((x) => x.remove());
            const text = clone.textContent.replace(/\s+/g, " ").trim();
            const rs = Math.max(1, parseInt(cell.getAttribute("rowspan") || "1", 10) || 1);
            const cs = Math.max(1, parseInt(cell.getAttribute("colspan") || "1", 10) || 1);
            for (let dr = 0; dr < rs; dr++) {
              while (grid.length <= ri + dr) grid.push([]);
              for (let dc = 0; dc < cs; dc++) {
                if (grid[ri + dr][ci + dc] === undefined) {
                  grid[ri + dr][ci + dc] = (replicateColspan || dc === 0) ? text : "";
                }
              }
            }
            ci += cs;
          });
        });
        const maxC = Math.max(0, ...grid.map((r) => r.length));
        return grid.map((r) => Array.from({ length: maxC }, (_, c) => r[c] ?? ""));
      };
      let theadTrs = [...tbl.querySelectorAll(":scope > thead > tr")];
      let tbodyTrs = [...tbl.querySelectorAll(":scope > tbody > tr")];
      if (!tbodyTrs.length) {
        const all = [...tbl.querySelectorAll(":scope > tr")];
        if (all.length > 1 && !theadTrs.length) { theadTrs = [all[0]]; tbodyTrs = all.slice(1); }
        else tbodyTrs = all;
      }
      const headGrid = theadTrs.length ? expand(theadTrs, true) : [];
      const bodyGrid = tbodyTrs.length ? expand(tbodyTrs, false) : [];
      const nCols = Math.max(0, ...(headGrid.map((r) => r.length)), ...(bodyGrid.map((r) => r.length)));
      if (!nCols || !bodyGrid.length) return;
      const headers = Array.from({ length: nCols }, (_, c) => {
        const parts = [];
        headGrid.forEach((r) => { const v = (r[c] || "").trim(); if (v && parts[parts.length - 1] !== v) parts.push(v); });
        return parts.length ? parts.join(" | ") : `Col_${c}`;
      });
      const rows = bodyGrid.filter((r) => r.some((x) => x.trim() !== "")).map((r) => Array.from({ length: nCols }, (_, c) => r[c] || ""));
      if (rows.length) tables.push({ table_idx: tables.length, label, caption, headers, rows });
    });
    return tables;
  }

  async function parseDocxArrayBuffer(buf) {
    if (!window.JSZip) throw new Error("JSZip library unavailable for .docx parsing.");
    const zip = await window.JSZip.loadAsync(buf);
    const docFile = zip.file("word/document.xml");
    if (!docFile) throw new Error("Missing word/document.xml in .docx archive.");
    const xml = new DOMParser().parseFromString(await docFile.async("string"), "text/xml");
    const tblNodes = [...xml.getElementsByTagNameNS("*", "tbl")];
    const tables = [];
    tblNodes.forEach((tbl, idx) => {
      const trs = [...tbl.children].filter((el) => el.localName === "tr");
      const rawRows = trs.map((tr) => {
        const tcs = [...tr.children].filter((el) => el.localName === "tc");
        return tcs.map((tc) => [...tc.getElementsByTagNameNS("*", "t")].map((t) => t.textContent).join("").replace(/\s+/g, " ").trim());
      }).filter((r) => r.some((c) => c !== ""));
      if (rawRows.length < 2) return;
      const nCols = Math.max(...rawRows.map((r) => r.length));
      const norm = rawRows.map((r) => Array.from({ length: nCols }, (_, c) => r[c] || ""));
      tables.push({ table_idx: tables.length, label: `Table ${idx + 1}`, caption: "Word (.docx) table", headers: norm[0], rows: norm.slice(1) });
    });
    return tables;
  }

  function colLettersToIndex(ref) {
    const m = String(ref || "").match(/^([A-Z]+)/i);
    if (!m) return 0;
    let idx = 0;
    for (const ch of m[1].toUpperCase()) idx = idx * 26 + (ch.charCodeAt(0) - 64);
    return idx - 1;
  }

  async function parseXlsxArrayBuffer(buf) {
    if (!window.JSZip) throw new Error("JSZip library unavailable for .xlsx parsing.");
    const zip = await window.JSZip.loadAsync(buf);
    let sharedStrings = [];
    const ssFile = zip.file("xl/sharedStrings.xml");
    if (ssFile) {
      const ssXml = new DOMParser().parseFromString(await ssFile.async("string"), "text/xml");
      sharedStrings = [...ssXml.getElementsByTagNameNS("*", "si")].map((si) =>
        [...si.getElementsByTagNameNS("*", "t")].map((t) => t.textContent).join("")
      );
    }
    const sheetNames = Object.keys(zip.files).filter((k) => /^xl\/worksheets\/sheet\d+\.xml$/i.test(k)).sort();
    const tables = [];
    for (const sName of sheetNames) {
      const sXml = new DOMParser().parseFromString(await zip.file(sName).async("string"), "text/xml");
      const rowNodes = [...sXml.getElementsByTagNameNS("*", "row")];
      const grid = [];
      for (const rn of rowNodes) {
        const rowArr = [];
        for (const cNode of [...rn.children].filter((el) => el.localName === "c")) {
          const ci = colLettersToIndex(cNode.getAttribute("r"));
          const tAttr = cNode.getAttribute("t");
          let val = "";
          if (tAttr === "s") {
            const vNode = [...cNode.children].find((el) => el.localName === "v");
            val = vNode ? (sharedStrings[parseInt(vNode.textContent, 10)] ?? "") : "";
          } else if (tAttr === "inlineStr") {
            val = [...cNode.getElementsByTagNameNS("*", "t")].map((t) => t.textContent).join("");
          } else {
            const vNode = [...cNode.children].find((el) => el.localName === "v");
            val = vNode ? vNode.textContent : "";
          }
          rowArr[ci] = String(val).replace(/\s+/g, " ").trim();
        }
        if (rowArr.some((x) => x && x !== "")) grid.push(rowArr);
      }
      if (grid.length < 2) continue;
      const nCols = Math.max(...grid.map((r) => r.length));
      const norm = grid.map((r) => Array.from({ length: nCols }, (_, c) => r[c] || ""));
      tables.push({ table_idx: tables.length, label: sName.split("/").pop(), caption: "Excel (.xlsx) sheet", headers: norm[0], rows: norm.slice(1) });
    }
    return tables;
  }

  function runAndRenderLive(tables, sourceName) {
    const findings = window.RCTVerifier.auditTablesJS(tables);
    lastLiveAudit = { sourceName, tables, findings };
    document.getElementById("checkerStatus").textContent = `Checked "${sourceName}": ${tables.length} table(s), ${findings.filter((f) => f.severity === "HARD_ERROR").length} HARD_ERROR, ${findings.filter((f) => f.severity === "SOFT_CHECK").length} SOFT_CHECK.`;
    renderFindingsAndTables(document.getElementById("liveResults"), tables, findings, 10);
  }

  const sandboxEl = document.getElementById("sandboxInput");
  sandboxEl.value = PRESETS.bp_swap;
  runAndRenderLive(parseDelimitedText(sandboxEl.value, "Sandbox Preset (BP Swap)"), "Sandbox Preset (BP Swap)");

  document.querySelectorAll(".preset-btn[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      sandboxEl.value = PRESETS[btn.dataset.preset];
      runAndRenderLive(parseDelimitedText(sandboxEl.value, btn.textContent), btn.textContent);
    });
  });

  sandboxEl.addEventListener("input", () => {
    runAndRenderLive(parseDelimitedText(sandboxEl.value, "Custom Sandbox Table"), "Custom Sandbox Table");
  });

  // File Drop & Browse
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");

  async function handleFiles(files) {
    if (!files || !files.length) return;
    const f = files[0];
    const name = f.name.toLowerCase();
    const statusEl = document.getElementById("checkerStatus");
    statusEl.textContent = `Reading "${f.name}" locally in browser memory...`;
    try {
      let tables = [];
      if (name.endsWith(".docx")) tables = await parseDocxArrayBuffer(await f.arrayBuffer());
      else if (name.endsWith(".xlsx")) tables = await parseXlsxArrayBuffer(await f.arrayBuffer());
      else if (name.endsWith(".xml") || name.endsWith(".nxml")) tables = parseJatsXmlString(await f.text());
      else if (name.endsWith(".csv") || name.endsWith(".tsv") || name.endsWith(".txt")) tables = parseDelimitedText(await f.text(), f.name);
      else throw new Error("Unsupported file type. Use .docx, .xlsx, .xml, .csv, or .tsv.");
      if (!tables.length) throw new Error("No structured tables were found inside this file.");
      runAndRenderLive(tables, f.name);
    } catch (err) {
      statusEl.textContent = `Error: ${err.message}`;
    }
  }

  dropzone.addEventListener("click", () => fileInput.click());
  fileInput.addEventListener("change", (e) => handleFiles(e.target.files));
  dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => { e.preventDefault(); dropzone.classList.remove("dragover"); handleFiles(e.dataTransfer.files); });

  // Live Open-Access PMC Lookup via Europe PMC REST API
  document.getElementById("pmcLookupBtn").addEventListener("click", async () => {
    let raw = document.getElementById("pmcInput").value.trim().toUpperCase();
    if (/^\d+$/.test(raw)) raw = `PMC${raw}`;
    const statusEl = document.getElementById("checkerStatus");
    if (!/^PMC\d{4,}$/.test(raw)) {
      statusEl.textContent = "Enter a valid open-access PMCID (for example, PMC12875868).";
      return;
    }
    statusEl.textContent = `Fetching open-access fullTextXML for ${raw} from Europe PMC...`;
    try {
      const resp = await fetch(`https://www.ebi.ac.uk/europepmc/webservices/rest/${encodeURIComponent(raw)}/fullTextXML`);
      if (!resp.ok) throw new Error(`Europe PMC returned HTTP ${resp.status} (article may not have open-access fullTextXML).`);
      const xmlText = await resp.text();
      const tables = parseJatsXmlString(xmlText);
      if (!tables.length) throw new Error(`${raw} XML loaded, but no structured JATS tables were found.`);
      runAndRenderLive(tables, `${raw} (Europe PMC XML)`);
    } catch (err) {
      statusEl.textContent = `PMC lookup notice: ${err.message}`;
    }
  });

  // Client-Side Standalone HTML QC Report Download
  document.getElementById("downloadReportBtn").addEventListener("click", () => {
    const htmlSnapshot = document.getElementById("liveResults").innerHTML;
    const report = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>QC Report — ${escapeHtml(lastLiveAudit.sourceName)}</title>
    <style>${document.querySelector('link[rel="stylesheet"]') ? "" : ""}body{font-family:system-ui,sans-serif;max-width:1100px;margin:28px auto;padding:0 16px;color:#0f172a;background:#f8fafc;}
    .kpi-grid{display:flex;gap:12px;margin-bottom:16px}.kpi-card,.card{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:12px 16px;margin-bottom:14px}
    .finding-card{border:1px solid #e2e8f0;border-radius:8px;padding:10px 14px;margin-bottom:10px}.finding-card.hard_error{background:#fef2f2;border-color:#fecaca}
    .sev-badge{padding:2px 8px;border-radius:4px;font-size:12px;font-weight:700;background:#dc2626;color:#fff}
    table.audit-table{width:100%;border-collapse:collapse;font-size:13px}table.audit-table th,table.audit-table td{border:1px solid #e2e8f0;padding:6px 8px}
    td.cell-hard_error{background:#fee2e2;color:#7f1d1d;font-weight:700;outline:2px solid #dc2626}</style></head>
    <body><h1>RCT Table Verifier — Deterministic QC Report</h1><p><strong>Source:</strong> ${escapeHtml(lastLiveAudit.sourceName)} · <strong>Zero AI / Zero Server Upload</strong></p>${htmlSnapshot}</body></html>`;
    const blob = new Blob([report], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `qc_report_${lastLiveAudit.sourceName.replace(/[^a-z0-9]+/gi, "_")}.html`;
    a.click();
    URL.revokeObjectURL(url);
  });
})();
