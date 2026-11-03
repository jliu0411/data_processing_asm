# Critical Review 2: Data Preparation ? V2

Reviewer: Codex, GPT-6-based coding agent, methodological/code reviewer. Exact backend ID is not exposed. This is a second sequential review of the implemented and executed V2 state by the same session, not an independent reviewer or Claude/GPT-5 session.
Review date: 2026-11-03 (America/Los_Angeles).
Source state: V2 archive and manifest in ../version_snapshots/; notebook stable IDs original-00 through original-30 correspond to the original zero-based cell numbers.

## Methodological completeness

V2 implements these phase-specific corrections: Added full numeric/schema checks, unknown-category tests, source/notebook feature parity and a test that transformed validation values cannot alter training imputer/scaler statistics. Original strengths and limitations in critique_v1.md still apply. No additional classifiers or new favorable split are justified by this review.

## Code correctness

Inspected locations: src/churn_inference.py; tests/test_review_contracts.py; original-12/13. 12 tests passed, including original 3 tests; medians/scaler stay at training value 2 despite a validation value of 1e9. No model/feature redesign introduced. Full notebook completed 17/17 cells; 12 unit tests passed. Failure correction and the uploaded-bundle loading failure are documented rather than treated as successes. Additional guard coverage is requested where relevant below.

## Statistical validity

Fitted transformations remain fold-contained, selection is validation-only and test metrics were independently recomputed from saved predictions. Full-data EDA/prior-result exposure still limits independence. This session cannot repair missing temporal/intervention data or establish economic benefit. Uncertainty and sparse positive-label support require careful interpretation.

## Reproducibility

Data hash and exact runtime versions are exported; V2 source and outputs are archived separately. V2 executed on Python 3.14/sklearn 1.8.0 locally. Original upload was built with sklearn 1.6.1 and fails in this runtime. Broad installation ranges are not an environment lock. Colab execution has not occurred in this session.

## Documentation quality

V2 records actual code locations and measured evidence. The residual omission below remains phase-specific and must be addressed before final assessment. Manual checklist items remain unchecked.

## Specific weakness, severity, evidence and missing subtask

| ID | Severity | Evidence / remaining weakness | Recommended correction |
|---|---|---|---|
| R2-3 | Medium | Validation function is copied into the standalone notebook without a parity guard; invalid bundle threshold, class order and probability-output guards lack tests. Locations: src/churn_inference.py; tests/test_review_contracts.py; original-12/13. | Test validator parity and exercise negative output/schema cases; record split membership hashes and feature schema without exposing customer IDs. |

Critical means invalidating; High significant issue; Medium meaningful weakness; Low minor. No critical invalidation of the reproduced ranking metrics is asserted. Missing CRISP-DM subtasks are the residual risk/verification/interpretation work described in this table, plus unavailable future operational evidence.

**Overall V2 score: 8.0/10.** Subjective same-session AI assessment, not a model-performance metric or predetermined improvement target. Revisions remain required. Final disposition and unresolved issues will be recorded after V3 implementation and execution.
