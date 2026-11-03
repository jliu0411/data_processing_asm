# SEMMA final five-phase critical review and revision summary

Date: November 3, 2026. Reviewer/implementer: **Codex, a GPT-6-based coding agent; exact backend identifier not exposed**. The expert persona guided rigorous review; no academic credentials or Claude/GPT-5 identity are claimed. This was one same-session reviewer working sequentially through Sample, Explore, Modify, Model and Assess. It does not establish independent external-model feedback.

## Executive assessment

All five phases received an original-V1 critique, implemented/tested V2, actual-V2 second critique and implemented/tested V3 before moving to the next phase. Exact phase prompts, round instructions, actual responses, timestamps, severity, evidence and subjective scores are in each `Phase_*` directory. Ten critiques and ten source checkpoints complement the preserved original archive.

The original project contained no real dataset or metrics, only explicitly unfilled manuscripts and an eight-test synthetic engineering record. The public mirror CSV was acquired and verified as **284,807 rows with 492 fraud labels**. SHA-256: `76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89`. Synthetic metrics were never used as actual fraud performance.

An incoming artifact ZIP was inspected after Sample/Explore revisions. It contains a real historical V1 run matching the acquired data hash. Its train/validation cuts shared a timestamp. Those results remain unchanged in `reports/generated_artifacts/`; corrected V3 results live in `artifacts/`. Test metrics became exposed at that inspection. The timestamp-integrity correction was recorded before inspection; subsequent results are nevertheless **corrected-protocol evaluations of an exposed test window**, not fresh independent confirmation.

Final model **LogReg_C0.1**, exact validation-F2 threshold **0.9998121282467486**, yields test AP **0.746075**, ROC-AUC **0.981808**, precision **0.757143** and recall **0.706667**. Confusion counts are TN 56,870 / FP 17 / FN 22 / TP 53. Top-0.5% review finds 64/75 fraud labels in 285 rows. Ranking targets pass, but **Brier 0.024062 is worse than prior baseline 0.001316**. No calibrated-probability, financial, fairness or production approval follows.

## V1 preservation and scope

[V1 original archive](version_snapshots/V1_original.zip) and [manifest](version_snapshots/V1_manifest.json) identify 28 original files before source edits. Raw data was absent at that checkpoint and was acquired separately; it remains Git-ignored rather than redistributed. Original archive/model outputs have not been overwritten. The review helpers and actual executed phase prefixes preserve the distinction between original source, newly observed data, implemented changes and measured outputs.

Two review utility files absent after the interrupted turn were restored verbatim from the preserved Phase_2_V3 source archive; their content was not invented anew. Sample and Explore work was continued rather than restarted. [Uploaded provenance](uploaded_artifact_provenance.json) records archive hash, historical execution and exposure.

## Phase comparisons and real revision decisions

Quality scores below are **subjective AI methodological/evidence assessments**, not measured ML performance, independent reviewer consensus, predetermined improvement targets or predicted grades. Final Assess remains 8.0 despite better evidence because calibration/exposure/source limitations remain material.

| Phase | V1 | V2 | V3 | Critique 1 and V2 correction | Critique 2 and V3 correction |
|---|---:|---:|---:|---|---|
| Sample | 6.5 | 8.0 | 8.5 | Row-count cuts split simultaneous Time values; grouped ties, strict ordering and sample/train summaries added | Source identity and overlap evidence incomplete; pinned observed checksum, saved membership digests and label-blind signature overlaps |
| Explore | 7.0 | 8.0 | 8.5 | Printed-only duplicates/descriptives, hidden amount extremes and absolute-only associations; exported training-only audits and signed correlations | Interpretation/PCA flags/sample-time coverage incomplete; generated measured checkpoint and training-only diagnostic tables |
| Modify | 7.0 | 8.0 | 8.5 | Labels cast before validation, bad scores accepted, sparse schema/fold tests; strict validation, shared preprocessing and tests added | CLI leaked all input columns and lacked bundle checks; score-only export, schema/class/probability contract and parity tests |
| Model | 7.0 | 8.0 | 8.5 | Row-based CV could split timestamp ties; grouped folds, class/time support, fit diagnostics and versions | Missing fold baseline/freeze artifact and label-maturity caveats; explicit baseline, deterministic ties, durable selection and zero-embargo limits |
| Assess | 7.0 | 8.0 | 8.0 | Exposed-test wording, missing row-level/calibration evidence, duplicate helpers and sparse inference checks; corrected and independently recomputed | Missing queue/ranking uncertainty and time errors, severe calibration, old-bundle compatibility; conditional diagnostics, explicit failed Brier comparison and actual legacy-runtime validation |

Each phase's `critique_v1.md`, `revision_v2.md`, `critique_v2.md` and `final_v3.md` provides specific source references and disposition. No extra model family, oversampling or outcome-guided predictor removal was added to inflate performance.

## Actual data and split findings

Timestamp grouping yields **170,888 / 56,957 / 56,962** train/validation/test rows and **360 / 57 / 75** fraud labels. Ranges are training Time 0-120396, validation 120397-145247 and test 145248-172792. The original incoming run used 170,884/56,961/56,962 rows; its final test window is identical. Nominal 60/20/20 proportions are approximate because ties belong together. Both two-fold expanding CV boundaries are also strictly ordered by distinct Time groups, with no stratification or future-fold fit.

The 25,000-row random train-period sample contains 62 fraud labels (0.248%), versus 0.210664% in full training. This is a realized sample difference, not proof of representativeness or a reason to redraw it. Training has zero missing cells, 640 full-row repeats and 5,263 repeated 29-feature model vectors excluding Time/Class. Signature overlap includes 312 train/test and 872 validation/test vectors. These label-blind checks cannot prove duplicate events: card and transaction IDs are absent, and hashes can collide. Rows were retained rather than cleaned based on exposed outcomes.

Training raw Amount fraud median is 11.385 versus genuine 21.9, while fraud mean is higher (111.5767 versus 87.2851). Outlier flags were not deletion criteria. V17 and V14 lead absolute training target correlation (0.4129 and 0.3456), but are anonymous PCA components with unknown business meanings. Feature interpretation stays training-only. Supplied source PCA may have been fitted outside the local train boundary; local scaler/imputer isolation cannot establish its provenance.

## Actual model and evaluation protocol

Four original configurations remain: logistic C0.1/C1.0 with balanced weights, and 50-tree depth-12 forests with leaf size 2/8 and balanced-subsample weights. Two expanding train-only folds group timestamps. Mean CV AP chooses within family; validation AP chooses family; validation F2, then precision and threshold tie breaks select the classification cutoff. Validation is not added into a final refit. No SMOTE or class undersampling is performed.

RF_leaf2 leads mean CV AP 0.790757 versus LogReg_C0.1 0.768992. Validation selects logistic at AP 0.755406 versus forest 0.754235; this narrow observed lead is not statistically certified. The source prior dummy is fitted on training labels and predicts no fraud at 0.5; its probabilities are not zero. Fold counts, prevalence, timestamp boundaries, training AP, timing and prior AP are exported.

Zero CV embargo is documented rather than presented as realistic label maturation: fraud-label availability timestamps do not exist. No choice of a purportedly correct banking delay can be justified from this release. [Selection freeze](../artifacts/metrics/selection_frozen.json) stores config, threshold, parameters, versions, source and exposure before each assessment; independent checks match the Model V3 record.

| Corrected test metric | Selected model | Prior baseline |
|---|---:|---:|
| accuracy | 0.999315 | 0.998683 |
| precision | 0.757143 | 0.000000 |
| recall | 0.706667 | 0.000000 |
| f1 | 0.731034 | 0.000000 |
| f2 | 0.716216 | 0.000000 |
| roc_auc | 0.981808 | 0.500000 |
| average_precision | 0.746075 | 0.001317 |
| brier | 0.024062 | 0.001316 |

Threshold workload is 70 flags (0.1229%); 53 carry fraud labels and 17 do not. Twenty-two fraud labels are missed. At 0.5% capacity, 285 reviews find 64 labels (22.4561% precision, 85.3333% recall, lift 170.55). At 1%, 570 reviews find 65 (11.4035% precision, 86.6667% recall, lift 86.61). Stable chronological tie policy is declared; each evaluated queue boundary has only one exactly equal score. Capacity lift is label concentration, not recovered loss or causal fraud prevention.

The original targets AP >= 0.10 and recall@0.5% >= 0.40 are met. There is no approved cost model, operational capacity or controlled intervention result. **Probability quality fails the prior-baseline Brier comparison.** Highest score decile mean is 0.4259 against observed fraud 0.01229, over 5,697 transactions. No test recalibration was performed.

## Original upload versus corrected V3

| Metric | Historical V1 upload | Corrected V3 |
|---|---:|---:|
| average_precision | 0.746083073 | 0.746074971 |
| roc_auc | 0.981809084 | 0.981808380 |
| brier | 0.024061993 | 0.024061882 |
| precision | 0.757142857 | 0.757142857 |
| recall | 0.706666667 | 0.706666667 |

These are different train/validation/CV protocols and runtimes evaluated on the same exposed final period. Their tiny score differences are not independent replications or an optimization gain. Original sklearn 1.6.1 bytes fail in local 1.8.0, then load successfully unchanged under isolated Python 3.13/sklearn 1.6.1 and reproduce all historical test/capacity results. Corrected 1.8.0 outputs have separate hashes. No serialized internals were patched.

## Uncertainty, errors and scientific limits

Exact conditional 95% precision/recall intervals are 0.6399-0.8517 and 0.5902-0.8062. Five hundred paired-row fixed-score bootstrap draws yield AP 0.6265-0.8517 and recall@0.5% 0.7704-0.9221. These assume IID transactions, hold the fitted model fixed, and omit training/selection variability, card dependence, source-PCA uncertainty and future shift. Their apparent numerical precision does not make those assumptions true.

Descriptive test row-quarters detect 17/23, 21/30, 10/11 and 5/11 fraud labels. The last recall is 0.4545. These are diagnostics, not independent train/test experiments; row-quarter boundaries may share timestamps because there is no fitting between them. No new threshold or model was selected in response.

The data span about two days, with no cardholder grouping keys, label-availability dates, original feature encoder, protected attributes, measured customer friction or review/loss costs. Long-term generalization, independence, fairness, operational benefit and ROI are not established. The model can only replay pre-existing PCA inputs; it cannot convert raw bank transactions into those inputs.

## Execution and automated verification

Ten phase runs were executed in order on the true CSV, each with a fresh local Windows Jupyter kernel. All passed. Phase prefixes contain Sample 3, Explore 5, Modify 6, Model 9 and complete Assess 15 code cells. Both V2 and V3 records are in `validation/review_runs/Phase_N_V2` and `Phase_N_V3`; scopes are deliberately distinguished from full-notebook execution.

Final [V3 status](../validation/review_runs/Phase_5_V3/execution_status.json) records 15/15 successful cells. [JUnit](../validation/review_runs/Phase_5_V3/unit_tests.xml) records **31 passing tests**, with zero failure/error. Original tests were 8 passes with a no-positive warning; revised helpers now define that case explicitly. Tests cover invalid labels/scores, empty/duplicate schema, timestamp ties, actual fold-fitted statistics/exclusions, notebook/source parity and inference contracts. Synthetic fixtures test code only.

[Independent artifact audit](../validation/review_runs/Phase_5_V3/artifact_validation.json) recomputes all model/baseline/queue metrics, checks frozen selection and strict CV time order, verifies all loaded-model test scores, saved inference, invalid input, CLI output from a different working directory and four readable real-data PNGs. [Legacy upload audit](../validation/review_runs/uploaded_bundle_validation.json) verifies original bytes/results separately. Executed output is retained in the final notebook and each phase prefix. Kernel transport/event-loop warnings were emitted; there was no notebook cell failure.

## Implemented files and traceability

- `src/fraud_utils.py`: strict schema/score validation, deterministic grouped partitions and folds, shared preprocessing and safe metrics/capacity behavior.
- `src/fraud_inference.py`: trusted-bundle loading/version errors and schema/class/threshold/probability checks, score-only output.
- `scripts/predict_batch.py`: shared validation/inference and explicit CSV/error behavior.
- `scripts/execute_review.py`, `validate_results.py`, `validate_uploaded_bundle.py`: actual execution/recomputation/compatibility evidence.
- Notebook: stable original-NN references, full actual final output, grouped chronology, training-only EDA exports, runtime and selection freeze, saved scores/calibration/uncertainty/errors and improved persistence.
- Tests: tie handling, invalid API inputs, isolation/parity and inference cases; direct scipy requirement and local version snapshot.
- Reports/README/evidence logs: real numbers/graphs, source/protocol separation, preserved history and remaining manual steps. `.gitignore` now allows verified artifacts to accompany report figures while the large CSV remains ignored.

[V1 original](version_snapshots/V1_original.zip), per-phase V2/V3 archives/manifests and the final source checkpoint preserve the evolution. Final [report validation](../reports/REPORT_VALIDATION.md) maps evidence. Existing CRISP-DM work and unrelated workspace changes were not edited.

## Unavailable actions and student handoff

The delivered notebook is locally executed; Google Colab runtime/browser execution is **not certified**. Student manual inspection and attribution/publishing checks remain pending. No public service, Medium publication or Git push was performed, and no video walkthrough was created.

If the coursework requires genuine GPT-5/Claude or independent reviewers, those exact external-model sessions remain unavailable here; use [EXTERNAL_REVIEW_HANDOFF.md](EXTERNAL_REVIEW_HANDOFF.md) and preserve full provider/model identity, exact prompt/context, raw response, timestamp and source version. Do not relabel these Codex records. Additional independent evaluation of improved models needs new future data, not another favorable partition of this exposed sample.

Final disposition: the five-phase review/revision task and local validation are complete with documented scientific limits. Recommended next work is governed processor data with event/entity keys and mature labels, prospective calibration and evaluation, and a predeclared cost-aware human-review pilot before any blocking or business-effectiveness claim.


Final source preservation: [Final_V3.zip](version_snapshots/Final_V3.zip) and [Final_V3_manifest.json](version_snapshots/Final_V3_manifest.json). Execution/model evidence remains separately under validation/review_runs and canonical artifacts.
