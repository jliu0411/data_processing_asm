# CRISP-DM final six-phase review and revision summary

Review date: **2026-11-03**, America/Los_Angeles. Reviewer: **Codex, a GPT-6-based coding agent; exact backend identifier not exposed**. This report records actual sequential review and implementation in one chat session. It does not claim independent reviewers, Claude/GPT-5 sessions, academic credentials, student manual verification or a hosted deployment.

## Executive summary

All six phases received separate first and second critiques, V2 revisions, and V3 final assessments. Original/intermediate source archives and SHA-256 manifests preserve traceability. Real IBM data was acquired and checksum-verified. V2 and V3 each executed all 17 notebook code cells in a fresh local Windows Jupyter kernel. The final notebook contains real V3 output; **19 automated tests passed**. The original uploaded artifacts remain unchanged.

The review improved evidence and operational correctness rather than optimizing already-exposed test scores. Final logistic regression and threshold 0.300 reproduce the uploaded metrics: AP **0.6334**, ROC-AUC **0.8427**, precision **0.4335**, recall **0.9332**. All metric differences versus the upload are zero except approximately 1.42e-15 in Brier, consistent with floating-point variation. The original test was excluded from fitting/selection but exposed through full-data EDA and earlier reports, so replay is not a fresh independent evaluation.

A genuine deployment defect was found: the original sklearn **1.6.1** bundle cannot load under local **1.8.0** because `_RemainderColsList` is unavailable. It was not patched or overwritten. An isolated Python 3.13/sklearn 1.6.1 check successfully loaded the unchanged original and reproduced all 1,409 test-row metrics plus the saved three-row inference example. A new compatible V3 bundle is available under canonical `artifacts/`.

## Initial project assessment

V1 already had a majority baseline, appropriate small-model comparison, stratified partitions, fold-fitted preprocessing, validation-only selection and noncausal interpretation. Weaknesses were selective schema/hash checks, sparse data-description exports, duplicated inference logic, insufficient invalid-input handling, missing runtime/evaluation evidence, overstated holdout-independence wording and absent uncertainty/support diagnostics. The repository was untracked; the existing Git HEAD alone could not preserve its actual source. Archives and file hashes were therefore used.

No demonstrated critical invalidation of the original discrimination metrics was found. The observed loading failure is a significant deployment compatibility issue, separate from whether the original model scores were numerically correct.

## Phase comparison and two review rounds

Scores are **subjective AI quality assessments**, not experimentally measured ML metrics, independent reviewer consensus or predicted grades. They reflect completeness, correctness, statistical caution, reproducibility and documented evidence. No score target was imposed in advance.

| Phase | V1 Score | V2 Score | V3 Score | Major improvements |
|---|---|---|---|---|
| Business Understanding | 7.0 | 8.0 | 8.5 | Capacity/F2 separation, proposed owners, economic assumptions and explicit release gates |
| Data Understanding | 6.5 | 8.0 | 8.5 | Always-on provenance, full schema/domains, descriptive/correlation evidence and measured interpretation |
| Data Preparation | 7.5 | 8.0 | 8.5 | Feature/validator parity, training-statistic isolation tests, membership hashes and schema |
| Modeling | 7.5 | 8.0 | 8.5 | Full CV grid, train/fold diagnostics, convergence checks and observed runtime versions |
| Evaluation | 6.5 | 7.5 | 8.0 | Recomputable predictions, honest exposure limits, conditional intervals and subgroup/calibration counts |
| Deployment | 5.5 | 7.0 | 8.0 | Shared input/scoring contract, version errors, actual compatible/legacy loading tests and monitoring references |

### Phase 1: Business Understanding

Critique 1 found that an F2-maximizing threshold could not be assumed to satisfy the hypothetical 10% contact capacity, and proposed stakeholders had no release responsibilities. V2 separated the research threshold and ranking queue, documented symbolic campaign value `N*(delta*m-c)` with all monetary/effect inputs explicitly unmeasured, and assigned proposed gate roles. Critique 2 requested residual risk ownership and concrete go/no-go status. V3 added the register and retained the original AP/ROC targets: both technical gates pass, while economic/operational approval remains pending. Actual owners and business inputs cannot be invented.

### Phase 2: Data Understanding

Critique 1 identified cached-file checksum bypass, an incomplete required-field set, missing descriptive/correlation exports and an overstated holdout claim after full-sample EDA. V2 hashes all inputs, checks the full schema/domain contract, exports numeric/category/missingness/correlation evidence and adds a field dictionary. Critique 2 found the new evidence lacked an explicit notebook interpretation. V3 generates measured findings: 7,043 customers, 21 columns, 0 duplicate IDs/full rows, 5,174 No and 1,869 Yes labels; all 11 missing totals occur at zero tenure. Tenure/total-charge Spearman correlation is 0.8892. Full-data EDA exposure and unknown feature/label timing are disclosed, not retrospectively repaired.

### Phase 3: Data Preparation

Critique 1 confirmed fold-contained learned transforms but found notebook/source duplication unguarded and only three feature-edge tests. V2 added feature parity, training-only imputer/scaler and unseen-category checks, plus inference schema/numeric validation. Critique 2 requested parity for the copied standalone validator, malformed-bundle checks and split evidence. V3 added those tests and membership digests. No learned preprocessing was moved outside training folds; deterministic zero-tenure handling and the original feature set remain unchanged. Membership evidence is hashed, with no plaintext customer-ID export.

### Phase 4: Modeling

Critique 1 found no full-grid/fold dispersion evidence or runtime metadata. V2 exports full CV grids, train AP, fold standard deviations and model/runtime parameters; fitting errors now raise explicitly. Critique 2 requested interpretation, convergence checking and observed exact versions. V3 addresses these without expanding the candidate search. Logistic train/CV AP is 0.6737/0.6627; forest 0.7689/0.6709 suggests a larger training gap. Validation AP still selects logistic, as designed. The version file describes the observed local environment, not a complete transitive lock or a verified Colab setup.

### Phase 5: Evaluation

Critique 1 challenged the unbiased-holdout claim, lack of row-level recomputation evidence and silent omission of small groups. V2 saves predictions without IDs, confusion counts, acceptance flags and subgroup denominators and corrects the independence claim. Critique 2 identified missing conditional uncertainty/calibration-bin counts and a two-year-contract group with only 9 positive labels despite total n=336. V3 adds 500 fixed-model paired-row bootstrap intervals, calibration-bin support, subgroup 2x2 counts, Wilson intervals and sparse-outcome warnings. There is no test-directed retuning, recalibration, feature removal or favorable replacement split.

### Phase 6: Deployment

Critique 1 found only required-field checks, repeated scoring code and working-directory-dependent model paths. V2 implements shared validation/scoring, root-relative resolution, UI parse/error handling and runtime metadata. Actual V2 testing exposed the old/new sklearn incompatibility. Critique 2 required an actionable compatibility path and richer monitoring evidence. V3 adds version-loading errors, input-quality diagnostics, training category/score/flag references, proposed response owners, compatible canonical artifacts, a matching-runtime test of the original, and Streamlit AppTest. Monitoring remains a documented plan/reference rather than a live operational service.

## Actual code and documentation changes

| Location | Implemented changes |
|---|---|
| `notebooks/01_CRISP_DM_Telco_Churn.ipynb` | Stable original-NN cell IDs, explicit gates, provenance/domains, actual data audit/plots, full CV diagnostics, saved predictions, conditional uncertainty, subgroup/calibration evidence, richer persistence/monitoring and actual V3 outputs |
| `src/churn_inference.py` | New shared raw schema/domain validator, trusted-bundle resolver/loader, class/schema/threshold/probability checks and batch-quality diagnostics |
| `scripts/predict_batch.py` | Shared scoring, explicit model selection, root-relative model paths and clear input errors |
| `deployment/app.py` | Shared scoring and parsing error handling, batch input-quality display and compatible artifact lookup |
| `scripts/execute_review_notebook.py` | Fresh-kernel stage replay with separate outputs/status and notebook validation |
| `scripts/validate_review_artifacts.py` | Metric/figure/bundle/input/CLI audit and explicit compatibility-failure recording |
| `scripts/validate_legacy_bundle.py` | Isolated matching-runtime validation of the unchanged original bundle |
| `tests/test_review_contracts.py` | Synthetic edge cases for actual preprocessing, function parity and inference contracts; no synthetic performance claims |
| `tests/test_deployment.py` | Actual compatible bundle loading and app-render check through Streamlit AppTest |
| `requirements-validated-local.txt` | Observed direct dependency versions for the successful local replay |
| Reports, READMEs and review logs | Empirical findings, field meanings, phase histories, compatibility boundaries and honest verification status |

Original `src/churn_features.py`, the model families, grids, seed 42, split fractions, AP selection and validation-F2 rule are preserved. Revision scripts under `validation/review_tools/` record how notebook source changed; they are one-time historical transformations, not idempotent training entrypoints.

## Execution and validation evidence

| Check | Actual result / evidence |
|---|---|
| Official CSV hash | `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`; provenance saved per stage |
| Original unit tests | 3 passed before revisions |
| V2 unit checks | 12 passed after first revision |
| V2 full real-data notebook | 17/17 code cells; [status](../validation/review_runs/V2/execution_status.json), [notebook](../validation/review_runs/V2/executed.ipynb) |
| V2 first failed attempt | New metadata lookup used Pipeline.get_params incorrectly; corrected to named_steps; [failure preserved](../validation/review_runs/V2/attempt_1_failed/execution_status.json) |
| V3 full real-data notebook | 17/17 code cells; [status](../validation/review_runs/V3/execution_status.json), [notebook](../validation/review_runs/V3/executed.ipynb) |
| Final automated tests | **19 passed**; [JUnit XML](../validation/review_runs/V3/unit_tests.xml) |
| Saved-metric recomputation | All metrics match saved predictions within 1e-12; [audit](../validation/review_runs/V3/artifact_validation.json) |
| Serialization/inference | V3 reload/direct predictions agree; malformed numerics rejected, unseen categories score safely; CLI scores real rows from another cwd |
| Original bundle compatibility | Fails in 1.8.0; succeeds unchanged in 1.6.1; [legacy check](../validation/review_runs/legacy_bundle_validation.json) |
| Figures | All six generated PNGs verify as readable files; no synthetic plots used in final empirical reports |
| Streamlit | AppTest loads actual compatible model and renders without errors; shared CSV scoring tested; full browser upload interaction not manually exercised |
| Google Colab | **Not executed in this session**. Standalone notebook source remains portable in design; browser/runtime-specific behavior is not verified |
| Student manual verification | **Not performed or signed off by this agent** |

Windows kernel event-loop/transport warnings occurred; notebook execution still passed. The local-only kernel is not a public deployment. The V2 metadata incident and cross-version model failure are retained rather than erased from the evidence.

## Verified empirical results and interpretation

Training/validation/test counts are **4,225 / 1,409 / 1,409**. Test confusion matrix: TN **579**, FP **456**, FN **25**, TP **349**. Accuracy is **0.6586**, lower than the majority baseline's **0.7346**, because the recall-oriented threshold flags 805 of 1,409 customers. The majority baseline predicts no churn labels and has AP **0.2654**. Model F1/F2 are **0.5920 / 0.7584** and Brier is **0.1677**.

The top 141 scores contain 106 churn labels: precision **0.7518**, lift **2.832**. This is label concentration under a separate capacity-based policy, not retention uplift. Technical ranking targets pass; business outcomes remain unmeasured.

| Metric | Point estimate | Conditional 95% bootstrap interval |
|---|---|---|
| Average precision | 0.6334 | 0.5812?0.6856 |
| ROC-AUC | 0.8427 | 0.8195?0.8644 |
| Precision | 0.4335 | 0.3952?0.4673 |
| Recall | 0.9332 | 0.9053?0.9556 |
| Precision at top 10% | 0.7518 | 0.6809?0.8264 |

These 500 percentile bootstrap draws resample paired labels/scores with the model/threshold fixed; top-decile membership is reranked within each draw. They assume IID rows and do not capture training/selection variability, earlier EDA exposure, future shift or intervention uncertainty. Subgroup Wilson intervals are descriptive and unadjusted for multiple comparisons; no fairness certification follows.

## Traceability and artifact policy

- [V1 original archive](version_snapshots/V1_original.zip) and [manifest](version_snapshots/V1_manifest.json): source before review edits; the newly acquired public CSV is explicitly identified in the manifest note.
- [V2 reviewed archive](version_snapshots/V2_reviewed.zip) and [manifest](version_snapshots/V2_manifest.json): first revision and second critiques, before V3 edits.
- [V3 final archive](version_snapshots/V3_final.zip) and [manifest](version_snapshots/V3_manifest.json): final source/documentation; run evidence stays under `validation/review_runs/`.
- `reports/generated_artifacts/`: unchanged original uploaded figures, metrics and sklearn 1.6.1 bundle.
- `artifacts/`: compatible final local V3 replay, with new diagnostics and metadata.
- Each `Phase_*` directory has separate critique_v1.md, revision_v2.md, critique_v2.md and final_v3.md. Numbered evidence logs point to those performed records.

## Final completeness and remaining limitations

All six CRISP-DM phases are implemented and have two real same-session review/revision rounds with source/verification evidence. This is suitable as a transparent educational case study with the disclosed limits, not a validated business rollout. Outstanding issues are prospective feature/label timing, representativeness, intervention response/economics, consent and operational ownership, agreed subgroup/drift tolerances, full dependency portability, real Google Colab execution, student manual inspection, publication/video links and any exact external-model review requirement.

Recommended next work: reproduce the final notebook in Colab and record its actual runtime; have the student inspect outputs and complete the manual checklist; obtain genuine external reviews if required; collect timestamped data and predeclare a future evaluation; agree capacity, costs and fairness/monitoring gates before a randomized campaign pilot. No additional favorable split or tuning on this exposed test is recommended.
