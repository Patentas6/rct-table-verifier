# Data Source Terms, Licenses, and Commercial Reuse Review

> [!NOTE]
> This review covers all external data sources queried by the `engine/` and `corpus/` pipeline: **Europe PMC** (`https://europepmc.org/`), **OpenAlex** (`https://help.openalex.org/`), and **ClinicalTrials.gov** (`https://clinicaltrials.gov/about-site/terms-conditions`), verified against our cached full-text JATS XML corpus.

---

## 1. Per-Paper License Audit (`corpus/corpus_manifest.json` + JATS XML `<permissions>`)

- **Complete Validated Corpus (`122` papers across Waves 1–4, exhausting all `229` `2015–2026` EPMC candidates):** **`122/122 (100%)` commercially reusable open licenses** (`121` `CC-BY` / `CC-BY 4.0`, plus `1` **`CC0 1.0` Public Domain** [`PMC4324943`]; **`0` `CC-BY-NC`**, **`0` `CC-BY-ND`**, **`0` restricted-copyright papers**).
  - JATS XML embedded license check: `100` papers carry an explicit license URL (`99` `creativecommons.org/licenses/by/4.0/`, `1` `creativecommons.org/publicdomain/zero/1.0/`), and all remaining `22` papers explicitly state `CC BY` / `CC-BY 4.0` inside XML `<permissions>` text (e.g., *JAMA Network Open*, *Frontiers*, Springer/BMC, Oxford/GSA).
- **What `CC-BY 4.0` Allows:**
  - Broad redistribution, text/data mining, dataset packaging, and **commercial or non-commercial** tool development.
  - **Mandatory Condition:** Preserve proper **attribution** (authors, article title, journal, year, DOI/PMCID, link to `https://creativecommons.org/licenses/by/4.0/`, and note if excerpts/tables were transformed or derived). Never imply author or journal endorsement.

---

## 2. Data Source Terms Summary

| Source | Governing License / Terms | Key Permissions & Constraints | Safe Engineering Practice in This Project |
| :--- | :--- | :--- | :--- |
| **Europe PMC** ([europepmc.org](https://europepmc.org/)) | Article-by-article licensing (Open Access Subset vs. publisher copyright) | Free API & XML access, **not** all indexed papers are commercially reusable. Using `LICENSE:"cc by"` restricts ingestion to `CC-BY` articles, and we double-check JATS XML `<license>`/`<permissions>`. | Enforce `CC-BY` query filter, log any non-`CC-BY` skips, store citation + DOI + license per row in `corpus_manifest.json`, and exclude `NC`/`ND` works. |
| **OpenAlex** ([help.openalex.org](https://help.openalex.org/)) | **CC0 1.0** (core metadata); publisher/article terms apply to PDFs | Bibliographic metadata (`title`, `doi`, `authorships`, `open_access` URLs) is dedicated to the **Public Domain (CC0 1.0)**. Hosted PDF endpoints for some publishers require an OpenAlex API key or publisher OA URLs. | Use OpenAlex metadata freely with recommended attribution; fallback PDFs still require `CC-BY` attribution; never bypass CAPTCHAs or Cloudflare gates. |
| **ClinicalTrials.gov API v2** ([clinicaltrials.gov/about-site/terms-conditions](https://clinicaltrials.gov/about-site/terms-conditions)) | **Not blanket CC0 globally.** U.S. government works are public domain inside the U.S.; international copyright & third-party sponsor IP may apply outside the U.S. | Free open API v2 (`~50 req/min`, no API key). Provided **"as is"** from sponsor submissions; prohibits implying NIH/NLM/U.S. Government endorsement. | Ship **derived factual compliance indicators** (`hasResults`, `overallStatus`, `EnrollmentCount` deltas) + canonical `https://clinicaltrials.gov/study/NCT...` links with attribution rather than re-publishing third-party protocol prose verbatim. |
