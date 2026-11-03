# Codex Task — KDD Grocery Market Basket Analysis: Five-Stage Reviews, V2/V3 Revisions, Final Report and Medium Article

## Role and restrictions

Act as an internationally recognized professor of Knowledge Discovery in Databases (KDD), frequent-pattern mining, statistical evaluation and applied retail analytics. You are an award-winning data mining textbook author and a rigorous academic critic.

The target assignment is a graduate-level San José State University **KDD project**, fully distinct from previous CRISP-DM churn and SEMMA fraud projects. Use the Kaggle `heeraldedhia/groceries-dataset` data and the existing Colab notebook; do not substitute another methodology.

**Preserve the existing project, original snapshot and all real artifacts.** Before edits, inspect the Git status and create a clean baseline commit or explicit source snapshot without destroying unrelated user changes. Work in a dedicated review branch if appropriate.

Do not invent criticisms, improvements, reviewer conversations, dataset statistics, notebook executions, model successes, or deployed services. Identify your **actual underlying model**; Codex is not equivalent to a review by Claude or a particular GPT-5 model unless that model truly performed the review. If external-model reviews are required and are not accessible, label that requirement *outstanding* and prepare real transcripts for the student to complete.

## Inputs to inspect

- `notebooks/01_KDD_Groceries_Market_Basket.ipynb`
- `src/kdd_utils.py`, `scripts/recommend.py`, `deployment/app.py`
- `tests/test_kdd_utils.py`
- `artifacts/metrics/*.json`, `artifacts/metrics/*.csv`, `artifacts/figures/*.png`, `artifacts/models/*.json`
- `reports/KDD_Report.md`, `reports/Medium_Article_Draft.md`, `reports/REPORT_VALIDATION.md`
- All five `reviews/Phase_*/Critic_Prompt.md` and `Evidence_Log.md` files
- Kaggle source and actual downloaded file provenance

If the real Kaggle dataset is inaccessible, *do not* claim real-data results. Synthetic test runs can confirm execution only. Do not make up metrics to complete the report.

## Main objective

For **each** KDD phase (1 Selection, 2 Preprocessing, 3 Transformation, 4 Data Mining, 5 Interpretation/Evaluation), perform:

1. Inspect the original code, notebook narrative and actual results (V1).
2. Produce **Critique Round 1**, with severity, evidence and 1–10 quality score.
3. Apply meaningful corrections **V2** (code + report), with testing.
4. Produce **Critique Round 2** on the *actual V2*, checking whether initial faults remain and identifying new substantive issues.
5. Apply further meaningful corrections **V3** and retest.
6. Save full critiques and change logs in unique dated files, tied to the original and revised file versions.
7. If there are no real issues requiring code changes, say so; improve explanation or test evidence where justified. Do not fabricate iterative accomplishments.

This produces a target of **10 real critiques (two per phase)** and source-diff-based version history. It is not enough to generate 10 generic documents without observing changes and actual reviewer outputs.

## Phase 1 — Selection: review priorities

- Is the business decision and data-mining question clearly distinguished from online recommendation effectiveness?
- Is Kaggle dataset provenance documented and original row-level schema verified?
- Is the unit of analysis a proxy basket by `(Member_number, Date)`, not an individual row or all purchases by member?
- Are possible multiple shopping trips per same day acknowledged?
- Are evaluation criteria and limitations specified before seeing the final test?

## Phase 2 — Preprocessing: review priorities

- Verify date parsing uses the actual `dd-mm-yyyy` format and rejects bad dates.
- Test null and empty member IDs, product names, duplicates and blank strings.
- Ensure repeated purchase lines are audited as possible quantities, not automatically deemed errors.
- Verify normalization does not merge unrelated products and every exclusion is traceable.
- Add meaningful edge-case tests and missing-value documentation.

## Phase 3 — Transformation: review priorities

- Verify correct grouping by member and date into distinct item-presence sets.
- Check whether total baskets, one-item share and basket size are reported.
- Ensure the chronological 60/20/20 split is by **whole dates** (no overlapping calendar day).
- Assess risks of recurring members across periods and changing product distributions.
- Check that test period cannot influence mining threshold selection.

## Phase 4 — Data Mining: review priorities

- Test Apriori frequent itemset support counts against brute-force calculations for small fixtures.
- Verify anti-monotonic pruning, maximum itemset size and deterministic output.
- Test directional rule confidence, lift, leverage, counts and support denominators.
- Verify stability and minimum joint count filters; do not merely rank extremely rare rules by lift.
- Review validation-only parameter search and compare to a simple popularity baseline.
- Inspect runtime performance and memory consumption for actual 38,765-line dataset.

## Phase 5 — Interpretation and Evaluation: review priorities

- Ensure the final held-out test was *not used* to choose mining thresholds or model ranking.
- Verify top-3 hit computation with deterministic one-item masking on eligible multi-item baskets.
- Compare popularity baseline, rules-only and rules+fallback with transparent coverage.
- Explain limitations of hidden-item basket completion: no real chronological shopping order, no accepted recommendation, no incremental sale.
- Verify temporal rule support/confidence/lift and appropriately flag low counts.
- Interpret actual real mining results without invented uplift, sales impact or causal statements.
- Verify prototype inference works with saved JSON rules and unseen items.

## Exact critique format per stage and round

- Reviewer model identity, date and exact V1/V2 sources inspected.
- Evaluation of KDD subtask completeness, code correctness, numerical validity, data leakage, reproducibility and data ethics.
- Table of issues with severity (Critical/High/Medium/Low), evidence references, rationale, recommended correction and verification required.
- 1–10 stage score supported by specific evidence.
- Revised code and report references; before/after diffs or Git commits.
- Actual tests run, outcomes, and unresolved limitations.
- Critique Round 2 must comment specifically on whether Round 1 concerns were resolved.

Store the real records under `reviews/Phase_*/` (either update `Evidence_Log.md` honestly or create `critique_v1.md`, `revision_v2.md`, `critique_v2.md`, `final_v3.md`). At the end, create `reviews/KDD_Final_Review_Summary.md` comparing V1/V2/V3 per stage. Preserve full review transcripts and source snapshots when possible.

## Execute and validate

1. Run `python -m pytest -q tests/test_kdd_utils.py`.
2. Execute the full notebook on the **actual** Kaggle dataset if accessible. If not, document environment limitations; do not copy synthetic outputs into real results.
3. Verify all exported metrics and graphs match the executed notebook.
4. Confirm dataset provenance and SHA256, number of baskets, dates, selected thresholds and rule counts.
5. Confirm the last test period was used for **only final evaluation**; if it was previously exposed, disclose it rather than pretending the result is independent.
6. Test JSON rule bundle with CLI and local demo; never claim hosted production deployment without actual evidence.
7. Save and check generated artifacts in `artifacts/` without overwriting the original uploaded evidence or changing the user's original file unexpectedly.

## Finalize report and Medium article

After the V3 notebook is verified on **real data**, complete:

- `reports/KDD_Report.md` (all five phases, business objective, source, methodology, actual tables, six actual graphs if generated, precise rule examples with counts/support/confidence/lift, frozen held-out comparison, limitations and actionable recommendations).
- `reports/Medium_Article_Draft.md` (approximately 1,500–2,500 words, plain-English explanation, five relevant real figures, actual rules and values, clear no-causality caveats; ready to paste into Medium).
- `reports/REPORT_VALIDATION.md` (metric-to-file provenance, verified figure locations, consistency checks, unresolved publication tasks).

Never use stale `[ACTUAL]` placeholders and do not silently remove unsupported findings. Where evidence is absent, flag it honestly.

## Publishability checks

- Every numerical claim is verifiable in `artifacts/metrics/summary.json`, exported CSVs, or executed cells.
- Every Markdown image link resolves to a real figure on disk.
- Every graph is accurately described and no figure silently comes from synthetic tests.
- The report and article agree on thresholds, item counts, support/confidence/lift and offline hit@3.
- Recommendations are framed as hypotheses for a controlled retail test.
- Video walkthrough is deferred until all three methodology projects are complete.

## Finish without stopping at an outline

Act on the repository now, inspect files, perform feasible code/report edits, execute tests, and save results. At the end return exact paths modified, whether real data ran, actual metrics, all critiques/revisions, test results, limitations and remaining manual steps (Colab execution, student verification, external GPT-5/Claude reviews, GitHub push, Medium publication and YouTube walkthrough).
