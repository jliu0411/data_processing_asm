# SEMMA report, article and review validation

Verified November 3, 2026 by Codex (GPT-6-based coding agent; exact backend ID unavailable). This is automated/AI evidence review, not student manual verification or an independent external model. The canonical corrected study is [summary.json](../artifacts/metrics/summary.json), generated at 2026-11-03T18:11:45.885008+00:00.

## Verified real data and method

| Claim | Actual evidence |
|---|---|
| 284,807 rows / 492 fraud labels / 0.17275% prevalence | Real CSV assertions; [source identity](../artifacts/metrics/source_identity.json), [dataset audit](../artifacts/metrics/dataset_audit.json) |
| Source SHA-256 | `76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89`; matches mirror and uploaded historical run |
| Train/validation/test sizes 170,888/56,957/56,962 | [temporal_splits.csv](../artifacts/metrics/temporal_splits.csv); 360/57/75 fraud labels |
| Strict cuts 120396 < 120397 and 145247 < 145248 | Same splits; [integrity](../artifacts/metrics/split_integrity.json); final window unchanged |
| EDA sample 25,000 / 62 fraud labels | [sample_representativeness.csv](../artifacts/metrics/sample_representativeness.csv), seed 42 |
| Training-only missingness/duplicates | [training_explore_audit.json](../artifacts/metrics/training_explore_audit.json); zero missing cells, 640 full-row repeats, 5,263 repeated model vectors |
| Amount means/medians/extremes | [training_amount_audit.csv](../artifacts/metrics/training_amount_audit.csv); no outlier deletion |
| Anonymous associations/PCA outliers | [signed correlations](../artifacts/metrics/train_signed_associations.csv), [absolute correlations](../artifacts/metrics/train_feature_associations.csv), [PCA flags](../artifacts/metrics/training_pca_outlier_flags.csv) |
| Train-only feature exploration | Executed notebook original-06/07; no test feature selection |
| Schema excludes Time/Class | [feature_schema.json](../artifacts/metrics/feature_schema.json); 29 model inputs |
| Fold-contained transforms and timestamp-safe CV | Source/AST/isolation tests; [fold evidence](../artifacts/metrics/temporal_cv_folds.csv) |
| Original four candidate configurations | Notebook original-11; [CV summary](../artifacts/metrics/temporal_cv_summary.csv) |
| Validation AP and F2-only selection | [validation_models.csv](../artifacts/metrics/validation_models.csv), [threshold search](../artifacts/metrics/validation_threshold_search.csv) |
| Selected LogReg_C0.1 / exact threshold 0.9998121282467486 | [selection freeze](../artifacts/metrics/selection_frozen.json); frozen Model V3 record agrees |

## Verified corrected test results

| Metric | Selected model | Prior baseline |
|---|---:|---:|
| accuracy | 0.999315 | 0.998683 |
| precision | 0.757143 | 0.000000 |
| recall | 0.706667 | 0.000000 |
| f1 | 0.731034 | 0.000000 |
| f2 | 0.716216 | 0.000000 |
| roc_auc | 0.981808 | 0.500000 |
| average_precision | 0.746075 | 0.001317 |
| brier | 0.024062 | 0.001316 |

Primary sources: [summary](../artifacts/metrics/summary.json), [model comparison](../artifacts/metrics/test_model_vs_baseline.csv), and [per-row predictions](../artifacts/metrics/test_predictions.csv). Independent recomputation verifies metrics and all 56,962 loaded-model scores within 1e-12; see [artifact validation](../validation/review_runs/Phase_5_V3/artifact_validation.json).

| Additional result | Value / source |
|---|---|
| Confusion | TN56870 / FP17 / FN22 / TP53; summary and recomputed predictions |
| Threshold workload | 70 / 56,962 = 0.1229%; exact full-precision threshold retained |
| Top 0.5% queue | 285 reviews, 64 fraud labels, precision 22.4561%, recall 85.3333%, lift 170.55 |
| Top 1% queue | 570 reviews, 65 fraud labels, precision 11.4035%, recall 86.6667%, lift 86.61 |
| Queue sources/ties | [capacity table](../artifacts/metrics/test_capacity_policy.csv), [tie audit](../artifacts/metrics/capacity_tie_audit.csv); one score at each boundary, declared stable ordering |
| Calibration failure | [bin counts](../artifacts/metrics/test_calibration_bins.csv); highest decile mean 0.4259 versus observed 0.01229; worse model Brier than baseline |
| Conditional precision/recall intervals | [uncertainty.json](../artifacts/metrics/uncertainty.json); exact binomial, independence assumed |
| Conditional AP/queue intervals | [500-draw fixed-score bootstrap](../artifacts/metrics/conditional_ranking_bootstrap.csv); IID assumption, no model refit |
| Time-window errors | [descriptive row-quarter table](../artifacts/metrics/test_time_block_errors.csv); last quarter detects 5/11, not a separate predictive experiment |
| Original acceptance gates | AP >=0.10 and recall@0.5% >=0.40 both met; business/calibration/production approval absent |

## Execution, tests and preservation

- [Full V2](../validation/review_runs/Phase_5_V2/execution_status.json) and [full V3](../validation/review_runs/Phase_5_V3/execution_status.json) each completed all 15 code cells on real data. Earlier phase V2/V3 prefixes passed 3/5/6/9 code cells for Sample/Explore/Modify/Model, in that order.
- [JUnit XML](../validation/review_runs/Phase_5_V3/unit_tests.xml): **31 tests passed**, zero failures/errors. Synthetic test fixtures verify contracts only; no synthetic fraud performance appears in reports.
- Actual saved inference examples, score-only CLI from another working directory, invalid Amount rejection and loaded-model agreement were tested against real data.
- Original uploaded archive and extracted figures/metrics/model remain under `reports/`. [Uploaded provenance](../reviews/uploaded_artifact_provenance.json) records hash/exposure. [Matching-runtime validation](../validation/review_runs/uploaded_bundle_validation.json) reproduces all historical original metrics/top-k values with unchanged model bytes under sklearn 1.6.1. Its 1.8.0 incompatibility is explicitly recorded.
- V1 source archive preserves 28 original files; per-phase V2/V3 checkpoints and final source snapshot retain changes. Five phase folders contain ten actual critiques, exact prompts/round instructions/responses and revision evidence.
- The final notebook includes actual V3 outputs; code has not been retuned to beat the uploaded test scores. Markdown clarification after execution does not change executable cells.
- Verified artifacts are no longer excluded by SEMMA/.gitignore; the 150-MB CSV remains ignored. This supports later publication of relative image links, but no push was performed.

## Figures and document consistency

Both manuscripts embed four actual canonical V3 graphs, with correct paths relative to `reports/`:

| Figure | Image | Origin / interpretation |
|---|---|---|
| 1 | [explore_overview.png](../artifacts/figures/explore_overview.png) | Training-only class imbalance, amounts, time quartiles and anonymous correlations |
| 2 | [model_selection.png](../artifacts/figures/model_selection.png) | Validation AP comparison and validation-F2 threshold; no test tuning |
| 3 | [test_diagnostics.png](../artifacts/figures/test_diagnostics.png) | Corrected fixed-model confusion, ROC and PR curves |
| 4 | [test_calibration.png](../artifacts/figures/test_calibration.png) | Score overstatement; not a fitted test recalibration |

PNG readability, local Markdown links, source metrics and unresolved-placeholder checks are performed before delivery. The report and Medium article use the same V3 summary, rather than combining historical V1 AP 0.746083 with corrected V3 AP 0.746075. Counts/thresholds, baseline semantics and capacity policies are consistent. New findings are interpreted as correlations/ranking, not causal or financial results.

## Unavailable evidence and manual steps

1. **Clean future evaluation:** uploaded V1 test metrics were observed before final review assessment. Final time window is unchanged; protocol corrections and exposed-window status are explicit. New future data, not another favorable split, is needed for a clean evaluation of further model improvements.
2. **Independent transactions and availability:** card/event keys, label-maturity timestamps and original PCA fitting population are unavailable. Zero-embargo chronology cannot establish banking availability or group independence. Conditional intervals can be too narrow.
3. **Calibrated probability/fairness/economics:** probability quality fails Brier comparison; no test recalibration is permitted. Protected attributes, review costs and controlled outcomes are missing. No fairness, financial benefit or production-readiness claim is made.
4. **External exact-model reviews:** existing reviews are same-agent Codex, not independent Claude/GPT-5. Use [external handoff](../reviews/EXTERNAL_REVIEW_HANDOFF.md) to record genuine required feedback; do not fabricate identities or transcripts.
5. **Colab and student checks:** local Windows execution does not verify a Google Colab browser/runtime run. The student must inspect code/output, verify runtime/package behavior, attribution and course requirements, and check final image rendering.
6. **Publication/video:** no public service, Git push or Medium publication was performed. Confirm repository/image URLs after publication. The video walkthrough remains deferred.

The [TensorFlow tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) confirms the public CSV mirror and original counts; its own neural-network performance is not used. The [Kaggle dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) page is reachable but dynamic. The [SAS SEMMA reference](https://support.sas.com/documentation/cdl/en/emcs/66392/HTML/default/n0pejm83csbja4n1xueveo2uoujy.htm) was confirmed in official indexed content; direct fetch timed out. Manual reference/rendering checks remain appropriate.

Delivery assessment: reviewed educational ranking/replay study with documented limitations. This is Codex's evidence assessment, not student manual sign-off, external reviewer independence or operational release approval.
