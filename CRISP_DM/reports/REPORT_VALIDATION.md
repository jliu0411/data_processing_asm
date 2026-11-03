# Final report and Medium article validation

**Review date:** November 3, 2026, America/Los_Angeles. **Reviewer/editor:** Codex, GPT-6-based coding agent; exact backend identifier not exposed. **Audience:** graduate assignment reviewers and general Medium readers. **Deliverables:** [technical report](CRISP_DM_Report.md) and [Medium article](Medium_Article_Draft.md).

This is an editorial and numerical verification of existing real-data V3 evidence. No model was retrained, no threshold was changed and no new split was selected for this writing task. Existing reviews, snapshots, notebook, model bundles and empirical metrics were preserved. One additional figure was generated solely from existing comparison CSVs.

## 1. Evidence inspected and execution claims

The current [V3 notebook](../notebooks/01_CRISP_DM_Telco_Churn.ipynb) has 17 code cells with execution counts and no stored error outputs. Its code matches the recorded V3 snapshot. [V3 execution status](../validation/review_runs/V3/execution_status.json) records a successful fresh local Windows kernel run on real data; [V2 status](../validation/review_runs/V2/execution_status.json) also records 17/17 successful code cells. These are historical execution records verified during this editorial task, not newly claimed notebook executions.

The [final JUnit XML](../validation/review_runs/V3/unit_tests.xml) reports **19 tests, zero failures, zero errors and zero skips**. This supports the test claim independently of the earlier chat summary. The evidence includes actual compatible-model loading in Streamlit AppTest; it does not establish full browser upload interaction, manual student inspection or Colab execution.

All 12 `critique_v1.md`/`critique_v2.md` files were inspected alongside the six final phase assessments and [final review summary](../reviews/CRISP_DM_Final_Review_Summary.md). Their source hashes match the historical V3 manifest. The current numbered evidence logs for phases 1 and 2 differ from the historical archive by an added manual/Colab disclosure and line endings; those existing differences were left untouched. No review history was rewritten for this task.

## 2. Verified dataset statistics and preparation

| Claim in the documents | Verified value | Primary evidence |
|---|---|---|
| Dataset dimensions | 7,043 rows; 21 source columns | [Quality summary](../artifacts/metrics/data_quality_summary.json); actual raw CSV |
| Source allocation | 19 raw predictors, identifier, target | [Feature schema](../artifacts/metrics/feature_schema.json); notebook `original-05`/`original-12` |
| Class distribution | No: 5,174 (73.46%); Yes: 1,869 (26.54%) | Quality summary; recomputed from raw `Churn` |
| Duplicate IDs / full records | 0 / 0 | Quality summary; recomputed from raw CSV |
| Missing numeric totals | 11, all at zero tenure | [Missingness context](../artifacts/metrics/totalcharges_missingness_context.csv); quality summary |
| Numeric IQR flags | 0 for tenure, monthly charges and total charges | [Outlier audit](../artifacts/metrics/outlier_audit.csv) |
| Numeric descriptive table | Tenure mean/median 32.37/29.00; monthly charges 64.76/70.35; converted total charges 2,283.30/1,397.48 | [Descriptive statistics](../artifacts/metrics/numeric_descriptive_statistics.csv) |
| Descriptive counts/ranges | 7,043 tenure/monthly observations; 7,032 converted totals; ranges match the report table | Same descriptive CSV; pre-imputation values |
| Correlations | Tenure/total 0.8892; monthly/total 0.6380 | [Spearman matrix](../artifacts/metrics/numeric_spearman_correlation.csv) |
| Segment rates and support | Month-to-month fiber: 54.61%, n=2,128; two-year fiber: 7.23%, n=429; month-to-month DSL: 32.22%, n=1,223 | [Segment rates](../artifacts/metrics/segment_rates.csv) |
| Training/validation/test | 4,225 / 1,409 / 1,409; seed 42; approximate 60%/20%/20% | [Summary](../artifacts/metrics/summary.json); [split digests](../artifacts/metrics/split_integrity.json); notebook `original-12` |
| Engineered predictor | Count of six positive add-on services, zero to six | Notebook `original-12`; [shared feature code](../src/churn_features.py) |
| Learned transforms | Fold-contained median/mode imputation, scaling and one-hot encoding | Notebook `original-13`/`original-15`; [contract tests](../tests/test_review_contracts.py) |

The raw file hash was recomputed and equals the official expected SHA-256: `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`. [Provenance](../artifacts/metrics/data_provenance.json) records that the local-path input matches the official bytes. Source identity does not verify customer observation dates or representativeness. Total-charge descriptive statistics exclude missing conversions and precede zero-tenure replacement; no billing currency is asserted.

## 3. Model selection and validation evidence

| Result / method | Verified value | Source |
|---|---|---|
| Selected model / threshold | LogisticRegression / 0.300 | [Summary](../artifacts/metrics/summary.json) |
| Logistic regression search | C = 0.1, 1.0, 10.0; max_iter 1500; balanced; best C = 1.0 | Notebook `original-15`; [CV comparison](../artifacts/metrics/cv_model_comparison.csv) |
| Forest search | 80 trees; depth 8/None; leaf 2/6; balanced_subsample; best depth 8, leaf 6 | Same notebook/CSV |
| CV design | Three stratified training-only folds; AP refit rule | Notebook `original-15` |
| Logistic CV AP / SD / ROC-AUC / train AP | 0.6627 / 0.0109 / 0.8471 / 0.6737 | CV comparison and [logistic grid](../artifacts/metrics/cv_grid_LogisticRegression.csv) |
| Forest CV AP / SD / ROC-AUC / train AP | 0.6709 / 0.0011 / 0.8464 / 0.7689 | CV comparison and [forest grid](../artifacts/metrics/cv_grid_RandomForest.csv) |
| Logistic validation AP / ROC-AUC | 0.6426 / 0.8363 | [Validation comparison](../artifacts/metrics/validation_model_comparison.csv) |
| Forest validation AP / ROC-AUC | 0.6331 / 0.8366 | Same validation CSV |
| Other validation table values | Accuracy, precision, recall, F1 and Brier generated directly from the CSV to four decimals | Same validation CSV; threshold 0.5 verified against notebook `original-16` |
| Threshold rule | Validation F2; 0.100 to 0.850 by 0.025; higher-threshold tie break | Notebook `original-17`; [threshold CSV](../artifacts/metrics/validation_threshold_search.csv) |
| Validation at 0.300 | F2 0.7391; precision 0.4205; recall 0.9118; flags 811 | Threshold CSV, selected row |

The text correctly distinguishes random forest's CV lead from logistic regression's validation-AP selection. No statistical significance of that small validation difference is asserted. AP is named as average precision rather than treated as interchangeable with trapezoidal PR-AUC. The baseline is a training-prior dummy, not a zero-probability model.

## 4. Verified test performance

The following values were independently recalculated during this editorial task from [saved test predictions](../artifacts/metrics/test_predictions.csv), at the unchanged threshold, and agree with [summary.json](../artifacts/metrics/summary.json) within absolute tolerance 1e-12. The documents' metric tables were populated from that summary.

| Metric | Selected logistic model | Training-prior baseline |
|---|---:|---:|
| Accuracy | 0.6586 | 0.7346 |
| Precision | 0.4335 | 0.0000 |
| Recall | 0.9332 | 0.0000 |
| F1-score | 0.5920 | 0.0000 |
| F2-score | 0.7584 | 0.0000 |
| ROC-AUC | 0.8427 | 0.5000 |
| Average precision | 0.6334 | 0.2654 |
| Brier score | 0.1677 | 0.1950 |

| Additional result | Verified value | Evidence / calculation |
|---|---|---|
| Test population and positives | 1,409 / 374 | Test predictions; summary |
| Confusion matrix | TN 579; FP 456; FN 25; TP 349 | Recomputed confusion matrix; [saved counts](../artifacts/metrics/test_confusion_matrix.json) |
| Flags / flag rate | 805 / 57.13% | 805 divided by 1,409 |
| Top-decile size / positives | 141 / 106 | Stable descending score ranking, recomputed |
| Top-decile precision / lift | 0.7518 / 2.832 | 106/141; divided by 374/1,409 |
| Highest calibration bin | n=176; mean score 0.8627; observed rate 0.7386 | [Calibration bins](../artifacts/metrics/test_calibration_bins.csv) |
| Other calibration bin example | n=176; mean score 0.6423; observed rate 0.3352 | Same bin CSV |
| Leading importance | Tenure 0.2358; internet 0.1149; contract 0.0656; total charges 0.0437; monthly charges 0.0234 | [Importance CSV](../artifacts/metrics/validation_permutation_importance.csv); three repeats in notebook `original-19` |
| Contract error table | All counts and recalls match saved rows | [Subgroups](../artifacts/metrics/subgroup_check.csv) |
| Two-year contract subgroup | n=336, 9 positives, 0 TP; recall interval 0.0000 to 0.2991 | Subgroup CSV, Wilson bounds |
| Recorded gender comparison | Recall female/male 0.9326/0.9337; precision 0.4523/0.4152 | Same subgroup CSV |
| Bootstrap method | 500 IID paired-row draws; seed 42; fixed model/threshold | Summary `conditional_bootstrap`; notebook `original-23` |
| Conditional AP interval | 0.5812 to 0.6856 | [Bootstrap CSV](../artifacts/metrics/test_conditional_bootstrap_intervals.csv) |
| Conditional recall interval | 0.9053 to 0.9556 | Same bootstrap CSV |
| Remaining report uncertainty rows | All eight metric bounds plus top-decile precision/lift populated from summary | Bootstrap CSV and summary |

The baseline values were also checked by reconstructing the original partition labels and scoring a constant training prior, without fitting a classifier. Precision's zero value follows `zero_division=0`. The technical gates retain the original AP > baseline and ROC-AUC > 0.70 targets. Business readiness is not established by their attainment.

## 5. Model artifact, inference and runtime evidence

The canonical [V3 bundle](../artifacts/models/churn_bundle.joblib) remains unchanged from its V3 manifest hash. A three-row scoring check against the actual raw sample reproduces the [inference demo](../artifacts/metrics/inference_demo.csv): 0.8113/True, 0.1135/False and 0.5253/True after rounding. These existing-sample rows are not described as independent new-customer validation.

Runtime claims match [runtime_versions.json](../artifacts/metrics/runtime_versions.json): Python 3.14.0, sklearn 1.8.0, NumPy 2.4.2 and pandas 2.3.3. [Direct-version records](../requirements-validated-local.txt) are not represented as a full transitive lock or a verified Colab runtime. The saved [artifact audit](../validation/review_runs/V3/artifact_validation.json) records successful canonical loading/direct equivalence and the original sklearn 1.6.1 bundle's failure under 1.8.0. [Legacy validation](../validation/review_runs/legacy_bundle_validation.json) records its unchanged success under Python 3.13.14/sklearn 1.6.1 and agreement with all test metrics. Those compatibility results were verified from saved evidence, not fabricated as new executions.

The shared validator, CLI and app source were inspected against the described input/score contract. Training category/score references, proposed owners and response rules exist in [monitoring metadata](../artifacts/metrics/monitoring_reference.json). References are descriptive; no running monitoring service or public endpoint is claimed.

## 6. Figure inventory and provenance

All image paths are relative to `reports/` and point to actual readable PNG files. Images have descriptive alt text, sequential figure numbers, titles and interpretations. The report uses canonical V3 assets consistently rather than mixing old and regenerated results.

| Figure file under `artifacts/figures/` | Technical report | Medium article | Source |
|---|---|---|---|
| `eda_overview.png` | Figure 1 | Figure 1 | Executed notebook `original-07`; actual raw data |
| `numeric_correlations.png` | Figure 2 | Not embedded | `original-09`; numeric Spearman matrix |
| `validation_model_comparison.png` | Figure 3 | Figure 2 | Added for this report; CV and validation comparison CSVs |
| `threshold_validation.png` | Figure 4 | Not embedded | `original-17`; validation threshold CSV |
| `test_model_diagnostics.png` | Figure 5 | Figure 3 | `original-22`; saved test predictions |
| `test_calibration.png` | Figure 6 | Figure 4 | `original-22`; test scores and calibration bins |
| `permutation_importance.png` | Figure 7 | Figure 5 | `original-19`; validation permutation-importance CSV |

The new comparison plot uses candidate order LogisticRegression/RandomForest, mean CV AP 0.6627/0.6709 and validation AP 0.6426/0.6331. Both panels use a zero-to-one vertical scale; there are no invented error bars or significance claims. It was generated with Matplotlib from existing CSVs and visually inspected. Existing graphs were reused; no model-generated illustration or synthetic performance graph was substituted.

## 7. Automated checks and analytical QA sign-off

The analysis QA skill's `qa_runner.py` was applied to the actual validation comparison CSV: **four PASS checks, zero WARN, zero FAIL** (nonempty rows, no entirely null columns, no duplicate rows and valid column names). Because that utility checks tabular hygiene rather than Markdown or scientific validity, separate checks covered:

- Actual raw-data dimensions/classes, duplicate counts and SHA-256; recomputed threshold metrics, confusion counts and top-decile counts.
- Constant-prior baseline reconstruction and saved three-row inference agreement, without model fitting.
- Direct artifact-to-table comparison for model metrics, CV, validation and bootstrap bounds; consistent model/threshold naming.
- All local Markdown links and images; thirteen numbered main report sections; seven report figures and five article figures.
- No unresolved bracketed publication placeholders, malformed interval separators or temporary generation markers.
- Approximately 2,000 words in the Medium article, within the requested 1,500-2,500 range.
- Historical review, source and metric preservation; only the two requested documents, this validation record and the added graph were created/updated for delivery.

| QA dimension | AI editorial assessment | Resolution / limitation |
|---|---|---|
| Question framing | PASS for scoped educational study | Prediction, prioritization and intervention benefits distinguished |
| Data sourcing | PASS with limitations | File identity verified; freshness/representativeness unavailable and disclosed |
| Transformations/calculations | PASS for reported evidence | Correct denominators and pre-imputation statistics; no joins; three inference rows checked |
| Statistical validity | PASS with scope caveats | Exposure, conditional uncertainty, no causal claims; subgroup comparisons descriptive/unadjusted |
| Findings/conclusions | PASS within stated scope | No unsupported financial, fairness, prospective or production acceptance |
| Presentation | PASS for Markdown source | Tables/links/figures checked; final Medium and GitHub rendering still needs human review |

This is **Codex's editorial sign-off for delivery with documented caveats**, not the student's manual approval, an independent external review or a production-release decision. Existing report weaknesses were resolved by integrating appended review notes, distinguishing selection stages, explaining calibration overprediction and removing stale placeholders. Unavailable empirical evidence remains unavailable rather than being filled with assumptions.

## 8. References, uncertainty and publication steps

External reference checks reached the IBM sample repository, the Kaggle dataset page and version-specific sklearn 1.8 documentation. Kaggle's dynamic page exposed no readable body, so the local checksum-matched CSV is the empirical authority. IBM's CRISP-DM overview is an indexed official reference, but full-page requests returned HTTP 403; manual browser verification of that reference remains appropriate. No fabricated author, publication or quotation was added.

The configured project remote, `https://github.com/jliu0411/data_processing_asm`, was verified through the connected GitHub repository metadata tool. The repository is public, but its reported size was zero; final local file publication is not established. The article labels publication as pending rather than claiming the completed project is already available online.

Remaining manual steps:

1. Inspect the finished documents, rendered figures and underlying outputs; the agent does not sign a student manual-verification checklist.
2. Execute the final notebook in Google Colab if required, recording its actual dependency versions and results. Existing local evidence cannot certify a Colab browser/runtime run.
3. Confirm instructor requirements for exact external reviewer models and AI-assistance disclosure. Twelve same-session Codex critiques exist; independent Claude/GPT-5 sessions are not established.
4. Publish/commit final repository contents under the verified URL, and check every relative image link in the published tree. This task did not push or publish files.
5. Paste/import the article into Medium, upload its five images, inspect tables/captions and adapt repository-local evidence links to verified public locations. Attach a video only after a real URL exists; no placeholder video link remains in the article.
6. Check dataset attribution/usage terms and course submission requirements. No exact observation date, current population representativeness, customer consent, campaign effectiveness or operating approval is inferred from the educational file.

No financial ROI, public service, future-period guarantee, fairness certification or retained-customer uplift is claimed. Those require additional data and approvals outside this report-writing task.
