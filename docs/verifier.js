/**
 * Pure-JS Deterministic Clinical Trial Table Verifier (Browser Edition).
 * Uses zero AI/LLMs and performs all checks locally in browser memory.
 * Note: Full 21-rule Python/SciPy suite (Fisher/Pearson/Student/Welch/statcheck/ClinicalTrials.gov)
 * runs in the open-source Python CLI and Windows Desktop App.
 */
(function (global) {
  "use strict";

  const N_PCT_RE = /^\s*(\d[\d,]*)\s*\(\s*(\d+(?:\.\d+)?)\s*%?\s*\)\s*$/;
  const COL_N_RE = /(?:^|\b|\()[Nn]\s*=\s*(\d[\d,\s]*\d|\d)(?:\b|\)|$)/;
  const MEAN_SD_RE = /^\s*(-?\d+(?:\.\d+)?)\s*(?:±|\+\/-|\(\s*±?\s*)\s*(\d+(?:\.\d+)?)\s*\)?\s*$/;
  const EST_CI_RE = /^\s*(-?\d+(?:\.\d+)?)\s*\(\s*(-?\d+(?:\.\d+)?)\s*(?:–|—|-|to|,|;)\s*(-?\d+(?:\.\d+)?)\s*\)\s*$/;
  const SD_MINMAX_RE = /±\s*\d+(?:\.\d+)?\s*\(\s*(-?\d+(?:\.\d+)?)\s*[–—-]\s*(-?\d+(?:\.\d+)?)\s*\)/;
  const CONTINUOUS_HINTS = [
    "mean", "sd", "iqr", "median", "age", "score", "years", "mmse", "moca", "bmi",
    "±", "ratio", "level", "pressure", "systolic", "diastolic", "duration", "95%", "ci", "range", "ledd", "mbmi"
  ];

  function toNum(s) {
    const n = Number(String(s || "").replace(/,/g, "").trim());
    return Number.isFinite(n) ? n : null;
  }

  function decimalsCount(s) {
    const m = String(s || "").trim().match(/\.(\d+)/);
    return m ? m[1].length : 0;
  }

  function isContinuousRow(rowLabel, rowCells) {
    const rl = String(rowLabel || "").toLowerCase();
    if (CONTINUOUS_HINTS.some((h) => rl.includes(h))) return true;
    return rowCells.slice(1).some((c) => /±/.test(c) || /\d\.\d+\s*[\[(]/.test(c));
  }

  function isPurePvalCol(header) {
    const hl = String(header || "").toLowerCase().trim();
    if (hl.includes(",") || hl.includes("χ") || hl.includes("chi") || /\b(95%|ci|or|hr|beta|diff|mean|estimate)\b/.test(hl)) {
      return false;
    }
    const leaf = hl.split("|").pop().trim();
    if (/\bdf\b/.test(leaf)) return false;
    return leaf === "p" || leaf.includes("p value") || leaf.includes("p-value") || /^p\d+$/.test(leaf);
  }

  function isTotalHeader(header) {
    const hl = String(header || "").toLowerCase();
    return /\b(total|all\s+patients|all\s+participants|overall|entire\s+cohort|combined)\b/.test(hl);
  }

  function erfApprox(x) {
    const sign = x < 0 ? -1 : 1;
    const ax = Math.abs(x);
    const t = 1 / (1 + 0.3275911 * ax);
    const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-ax * ax);
    return sign * y;
  }

  function normalTwoSidedP(z) {
    const cdf = 0.5 * (1 + erfApprox(Math.abs(z) / Math.SQRT2));
    return Math.max(0, Math.min(1, 2 * (1 - cdf)));
  }

  function auditTablesJS(tables) {
    const findings = [];
    for (const tbl of tables) {
      const headers = tbl.headers || [];
      const rows = tbl.rows || [];
      const tIdx = tbl.table_idx ?? 0;

      // Column N from headers
      const colNs = headers.map((h) => {
        const m = String(h || "").match(COL_N_RE);
        return m ? parseInt(m[1].replace(/[\s,]/g, ""), 10) : null;
      });

      const totalCols = [];
      const armCols = [];
      headers.forEach((h, ci) => {
        if (ci === 0 || isPurePvalCol(h)) return;
        if (isTotalHeader(h)) totalCols.push(ci);
        else if (colNs[ci] !== null) armCols.push(ci);
      });
      const pvalCols = [];
      headers.forEach((h, ci) => { if (ci > 0 && isPurePvalCol(h)) pvalCols.push(ci); });

      const sbpRows = [];
      const dbpRows = [];

      rows.forEach((row, rIdx) => {
        const rowLabel = String(row[0] || "").trim();
        const rlLow = rowLabel.toLowerCase();
        const rowContinuous = isContinuousRow(rowLabel, row);

        if (rlLow.includes("systolic") && !rlLow.includes("diastolic") && !rlLow.includes("change")) sbpRows.push(rIdx);
        if (rlLow.includes("diastolic") && !rlLow.includes("systolic") && !rlLow.includes("change")) dbpRows.push(rIdx);

        // 1 & 2. n (%) checks: n_gt_N, n_pct_mismatch
        if (!rowContinuous) {
          for (let cIdx = 1; cIdx < Math.min(row.length, headers.length); cIdx++) {
            const cell = String(row[cIdx] || "").trim();
            const m = cell.match(N_PCT_RE);
            const N = colNs[cIdx];
            if (m && N && N > 0) {
              const nVal = toNum(m[1]);
              const repPct = toNum(m[2]);
              const hl = headers[cIdx].toLowerCase();
              if (nVal !== null && repPct !== null && !hl.includes("median") && !hl.includes("iqr") && !hl.includes("95%")) {
                if (nVal > N) {
                  findings.push({
                    severity: "HARD_ERROR",
                    check_id: "n_gt_N",
                    table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                    row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                    detail: `Numerator n = ${nVal} exceeds column N = ${N}.`
                  });
                } else {
                  const exactPct = (nVal / N) * 100;
                  const dp = decimalsCount(m[2]);
                  const tol = 0.5 * Math.pow(10, -dp) + 0.15;
                  if (Math.abs(exactPct - repPct) > tol) {
                    if (exactPct > repPct + tol) {
                      findings.push({
                        severity: "HARD_ERROR",
                        check_id: "n_pct_mismatch",
                        table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                        row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                        detail: `${nVal}/${N} = ${exactPct.toFixed(Math.max(1, dp))}%, which cannot round down to ${repPct}% (too low even with complete data).`
                      });
                    } else if (repPct > exactPct + tol) {
                      findings.push({
                        severity: "SOFT_CHECK",
                        check_id: "n_pct_mismatch_missing_data",
                        table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                        row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                        detail: `${nVal}/${N} = ${exactPct.toFixed(1)}% vs printed ${repPct}% (plausible missing-data denominator ~${Math.round(nVal * 100 / repPct)}).`
                      });
                    }
                  }
                }
              }
            }
          }
        }

        // 4. Total vs Sum of Arms
        if (totalCols.length === 1 && armCols.length >= 2 && !rowContinuous) {
          const tCol = totalCols[0];
          const tMatch = String(row[tCol] || "").trim().match(N_PCT_RE) || String(row[tCol] || "").trim().match(/^\s*(\d[\d,]*)\s*$/);
          const armMatches = armCols.map((c) => {
            const s = String(row[c] || "").trim();
            return s.match(N_PCT_RE) || s.match(/^\s*(\d[\d,]*)\s*$/);
          });
          if (tMatch && armMatches.every(Boolean)) {
            const tN = toNum(tMatch[1]);
            const armSum = armMatches.reduce((acc, am) => acc + (toNum(am[1]) || 0), 0);
            if (tN !== null && armSum !== tN) {
              findings.push({
                severity: "HARD_ERROR",
                check_id: "total_arm_sum_mismatch",
                table_idx: tIdx, row_idx: rIdx, col_idx: tCol,
                row_label: rowLabel, col_label: headers[tCol], cell_value: String(row[tCol]),
                detail: `Total count ${tN} disagrees with sum of arms (${armSum}).`
              });
            }
          }
        }

        // 5-13. Cell-level CI, min-max, IQR, p-value, scale bounds, Altman-Bland
        for (let cIdx = 1; cIdx < Math.min(row.length, headers.length); cIdx++) {
          const cell = String(row[cIdx] || "").trim();
          const hl = headers[cIdx].toLowerCase();
          if (!cell || cell === "-" || cell === "—") continue;

          // p-value out of [0, 1]
          if (isPurePvalCol(headers[cIdx])) {
            const pv = toNum(cell.replace(/^[<>≤≥]\s*/, ""));
            if (pv !== null && (pv < 0 || pv > 1)) {
              findings.push({
                severity: "HARD_ERROR",
                check_id: "pvalue_out_of_bounds",
                table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                detail: `Printed p-value ${pv} lies outside valid range [0, 1].`
              });
            }
          }

          // min-max inverted after ± SD
          const mm = cell.match(SD_MINMAX_RE);
          if (mm) {
            const lo = Number(mm[1]), hi = Number(mm[2]);
            if (lo > hi) {
              findings.push({
                severity: "HARD_ERROR",
                check_id: "inverted_minmax",
                table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                detail: `Min–max bounds (${lo}–${hi}) are inverted (min > max).`
              });
            }
          }

          // estimate outside CI / inverted CI / inverted IQR
          const ciM = cell.match(EST_CI_RE);
          const looksLikeCI = rlLow.includes("ci") || hl.includes("ci") || hl.includes("95%") || rlLow.includes("95%");
          const looksLikeIQR = rlLow.includes("iqr") || hl.includes("iqr") || rlLow.includes("median") || hl.includes("median");
          if (ciM && !hl.includes("n (%)") && !N_PCT_RE.test(cell)) {
            const est = Number(ciM[1]), lo = Number(ciM[2]), hi = Number(ciM[3]);
            if (looksLikeCI) {
              if (lo > hi) {
                findings.push({
                  severity: "HARD_ERROR",
                  check_id: "inverted_ci",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Lower CI bound (${lo}) exceeds upper CI bound (${hi}).`
                });
              } else if (est < lo - 1e-6 || est > hi + 1e-6) {
                findings.push({
                  severity: "HARD_ERROR",
                  check_id: "estimate_outside_ci",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Point estimate ${est} lies outside its reported CI [${lo}, ${hi}].`
                });
              } else if (pvalCols.length === 1 && cIdx !== pvalCols[0] && lo > -1e9 && hi > lo) {
                // Altman-Bland CI-implied p-value check against adjacent pure p-value column
                const pCell = String(row[pvalCols[0]] || "").trim();
                const repP = toNum(pCell.replace(/^[<>≤≥=p\s]+/i, ""));
                if (repP !== null && repP >= 0 && repP <= 1 && !/^[<≤]/.test(pCell)) {
                  const isRatio = /\b(or|hr|rr|irr|odds ratio|hazard ratio|risk ratio)\b/.test(hl + " " + rlLow);
                  let z = null;
                  if (isRatio && est > 0 && lo > 0 && hi > 0) {
                    const seLog = (Math.log(hi) - Math.log(lo)) / (2 * 1.96);
                    if (seLog > 0) z = Math.abs(Math.log(est)) / seLog;
                  } else if (!isRatio && (lo <= 0 && hi >= 0 || est !== 0)) {
                    const se = (hi - lo) / (2 * 1.96);
                    if (se > 0) z = Math.abs(est) / se;
                  }
                  if (z !== null && Number.isFinite(z)) {
                    const pImp = normalTwoSidedP(z);
                    if ((lo > (isRatio ? 1 : 0) || hi < (isRatio ? 1 : 0)) && repP > 0.12 && pImp < 0.04) {
                      findings.push({
                        severity: "HARD_ERROR",
                        check_id: "ci_implied_pvalue_mismatch",
                        table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                        also_col_idx: pvalCols[0],
                        row_label: rowLabel, col_label: `${headers[cIdx]} vs ${headers[pvalCols[0]]}`,
                        cell_value: `${cell} | p=${pCell}`,
                        detail: `95% CI implies p ≈ ${pImp.toFixed(4)}, conflicting with printed p = ${pCell}.`
                      });
                    }
                  }
                }
              }
            } else if (looksLikeIQR || rlLow.includes("range")) {
              if (lo > hi) {
                findings.push({
                  severity: "HARD_ERROR",
                  check_id: "inverted_minmax",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Printed bounds (${lo}–${hi}) have lower > upper.`
                });
              } else if (est < lo - 1e-6 || est > hi + 1e-6) {
                findings.push({
                  severity: "HARD_ERROR",
                  check_id: "estimate_outside_ci",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Median ${est} falls outside printed IQR/range [${lo}, ${hi}].`
                });
              }
            }
          }

          // Clinical scale physiological bounds (MMSE, MoCA, Age, BMI)
          const isChangeRowOrCol = /change|diff|delta|variation|slope|beta|fold|ratio|CI/i.test(rowLabel + " " + hl);
          if (!isChangeRowOrCol && !isPurePvalCol(headers[cIdx])) {
            const firstM = cell.match(/^\s*(-?\d+(?:\.\d+)?)/);
            if (firstM) {
              const val = Number(firstM[1]);
              if (/\b(mmse|moca)\b/i.test(rowLabel) && (val < 0 || val > 30)) {
                findings.push({
                  severity: "HARD_ERROR", check_id: "clinical_scale_out_of_bounds",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Cognitive scale score ${val} lies outside valid [0, 30] range.`
                });
              } else if (/\bbmi\b/i.test(rowLabel) && !/\bmbmi\b/i.test(rowLabel) && (val < 10 || val > 80)) {
                findings.push({
                  severity: "HARD_ERROR", check_id: "clinical_scale_out_of_bounds",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `BMI value ${val} lies outside plausible physiological [10, 80] range.`
                });
              } else if (/^age\b/i.test(rowLabel) && (val < 0 || val > 120)) {
                findings.push({
                  severity: "HARD_ERROR", check_id: "clinical_scale_out_of_bounds",
                  table_idx: tIdx, row_idx: rIdx, col_idx: cIdx,
                  row_label: rowLabel, col_label: headers[cIdx], cell_value: cell,
                  detail: `Age value ${val} lies outside [0, 120] years.`
                });
              }
            }
          }
        }

        // Total mean & SD Law of Total Variance across 2+ arms + 1 Total column (continuous rows only, never n (%))
        if (rowContinuous && totalCols.length === 1 && armCols.length >= 2 && !/\bn\s*\(\s*%\s*\)/i.test(rlLow)) {
          const tCol = totalCols[0];
          const tMS = String(row[tCol] || "").trim().match(MEAN_SD_RE);
          const armMS = armCols.map((c) => {
            const m = String(row[c] || "").trim().match(MEAN_SD_RE);
            return m && colNs[c] ? { mean: Number(m[1]), sd: Number(m[2]), n: colNs[c] } : null;
          });
          if (tMS && armMS.every(Boolean)) {
            const tMean = Number(tMS[1]);
            const tSd = Number(tMS[2]);
            const minA = Math.min(...armMS.map((a) => a.mean));
            const maxA = Math.max(...armMS.map((a) => a.mean));
            if (tMean < minA - 0.15 || tMean > maxA + 0.15) {
              findings.push({
                severity: "HARD_ERROR", check_id: "total_mean_impossible",
                table_idx: tIdx, row_idx: rIdx, col_idx: tCol,
                row_label: rowLabel, col_label: headers[tCol], cell_value: String(row[tCol]),
                detail: `Pooled Total mean ${tMean} falls outside subgroup means [${minA}, ${maxA}].`
              });
            } else {
              const Ntot = armMS.reduce((s, a) => s + a.n, 0);
              const pooledMean = armMS.reduce((s, a) => s + a.n * a.mean, 0) / Ntot;
              const sumSq = armMS.reduce((s, a) => s + (a.n - 1) * a.sd * a.sd + a.n * Math.pow(a.mean - pooledMean, 2), 0);
              const expSd = Math.sqrt(sumSq / Math.max(1, Ntot - 1));
              if (tSd < expSd * 0.65 || tSd > expSd * 1.45) {
                findings.push({
                  severity: "HARD_ERROR", check_id: "total_sd_impossible",
                  table_idx: tIdx, row_idx: rIdx, col_idx: tCol,
                  row_label: rowLabel, col_label: headers[tCol], cell_value: String(row[tCol]),
                  detail: `Printed Total SD ${tSd} violates Law of Total Variance (expected ~${expSd.toFixed(2)}).`
                });
              }
            }
          }
        }
      });

      // 3. Subgroup Male + Female > N overflow (consecutive sex rows)
      for (let r = 0; r < rows.length; r++) {
        const l1 = String(rows[r][0] || "").toLowerCase();
        if (/\b(male|men)\b/.test(l1) && !/\b(female|women)\b/.test(l1)) {
          for (let r2 = r + 1; r2 < Math.min(rows.length, r + 4); r2++) {
            const l2 = String(rows[r2][0] || "").toLowerCase();
            if (/\b(female|women)\b/.test(l2)) {
              for (let c = 1; c < headers.length; c++) {
                const N = colNs[c];
                if (!N) continue;
                const m1 = String(rows[r][c] || "").match(/^\s*(\d[\d,]*)\s*(?:\(|$)/);
                const m2 = String(rows[r2][c] || "").match(/^\s*(\d[\d,]*)\s*(?:\(|$)/);
                if (m1 && m2) {
                  const s = Number(m1[1].replace(/,/g, "")) + Number(m2[1].replace(/,/g, ""));
                  if (s > N) {
                    findings.push({
                      severity: "HARD_ERROR", check_id: "subgroup_overflow",
                      table_idx: tIdx, row_idx: r, also_row_idx: r2, col_idx: c,
                      row_label: `${rows[r][0]} + ${rows[r2][0]}`, col_label: headers[c],
                      cell_value: `${m1[1]} + ${m2[1]} = ${s} > ${N}`,
                      detail: `Mutually exclusive sex counts (${m1[1]} + ${m2[1]} = ${s}) exceed column N = ${N}.`
                    });
                  }
                }
              }
              break;
            }
          }
        }
      }

      // 8. Systolic < Diastolic BP swap
      if (sbpRows.length > 0 && dbpRows.length > 0) {
        const sr = sbpRows[0], dr = dbpRows[0];
        for (let c = 1; c < headers.length; c++) {
          if (isPurePvalCol(headers[c])) continue;
          const ms = String(rows[sr][c] || "").match(/^\s*(-?\d+(?:\.\d+)?)/);
          const md = String(rows[dr][c] || "").match(/^\s*(-?\d+(?:\.\d+)?)/);
          if (ms && md) {
            const sv = Number(ms[1]), dv = Number(md[1]);
            if (sv >= 30 && dv >= 30 && sv < dv) {
              findings.push({
                severity: "HARD_ERROR", check_id: "bp_swap",
                table_idx: tIdx, row_idx: sr, also_row_idx: dr, col_idx: c,
                row_label: `${rows[sr][0]} vs ${rows[dr][0]}`, col_label: headers[c],
                cell_value: `${sv} vs ${dv}`,
                detail: `Systolic BP (${sv}) is lower than Diastolic BP (${dv}) in the same column — likely swapped rows.`
              });
            }
          }
        }
      }

      // 14 & 15. Duplicate continuous decimal blocks across rows or arms
      if (armCols.length >= 2) {
        for (let i = 0; i < armCols.length; i++) {
          for (let j = i + 1; j < armCols.length; j++) {
            const c1 = armCols[i], c2 = armCols[j];
            let matches = 0;
            rows.forEach((r) => {
              const v1 = String(r[c1] || "").trim(), v2 = String(r[c2] || "").trim();
              if (v1 && v1 === v2 && /\d\.\d/.test(v1)) matches++;
            });
            if (matches >= 4) {
              findings.push({
                severity: "SOFT_CHECK", check_id: "duplicate_data_arm_block",
                table_idx: tIdx, row_idx: 0, col_idx: c1, also_col_idx: c2,
                row_label: "Multiple continuous rows", col_label: `${headers[c1]} vs ${headers[c2]}`,
                cell_value: `${matches} identical decimal cells`,
                detail: `${matches} continuous decimal rows are byte-identical across two arm columns.`
              });
            }
          }
        }
      }
    }
    return findings;
  }

  global.RCTVerifier = { auditTablesJS };
})(window);
