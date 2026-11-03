# Critical Review 1: Data Preparation ? V1 original

Reviewer: Codex, GPT-6-based coding agent, acting as methodological and code reviewer. Exact backend model identifier is not exposed; no claim of Claude, GPT-5, academic credentials or independent reviewer status is made.
Review date: 2026-11-03 (America/Los_Angeles). This is the first review round in the current session.
Source state: [V1 original archive](../version_snapshots/V1_original.zip), [SHA-256 manifest](../version_snapshots/V1_manifest.json). Notebook cell references are zero-based.

## Scope and assessments

**Evidence inspected:** Notebook cells 12-13; src/churn_features.py; tests/test_features.py.

**Methodological completeness:** Deterministic feature construction precedes splitting; medians/scaling/encoding are inside CV pipelines. ID overlap checks and target exclusion are correct.

**Code correctness:** Source and notebook duplicate add_features without an equivalence check. Existing tests cover only three deterministic edge cases, not fitted-statistic isolation or unknown categories.

**Statistical validity:** No learned-statistic leakage is evident in the implementation. Full-data exploratory exposure is a distinct limitation. No row deletion or resampling is warranted solely by imbalance.

**Reproducibility:** Seed 42, split rules and source URL are explicit. V1 lacks an exact runtime manifest and cached-input verification. The supplied artifact timestamp is historical execution evidence, not proof of execution in this review session.

**Documentation quality:** Phase intent is present, but specific evidence and unresolved gates below need explicit traceability. No student manual verification is inferred.

## Specific weaknesses and missing CRISP-DM subtasks

| ID | Severity | Evidence and issue | Required correction |
|---|---|---|---|
| P1 | Medium | Cell 12 copies src/churn_features.py; no parity guard exists. | Test notebook/source feature-function parity and preserve deterministic missing-total handling. |
| P2 | Medium | tests/test_features.py does not fit the preprocessing pipeline or exercise deployment schema failures. | Add training-statistic and unseen-category tests plus finite/invalid input checks without reporting synthetic model quality. |

Severity definitions: Critical invalidates results; High is a significant methodological/technical issue; Medium is a meaningful improvement; Low is minor documentation. No Critical issue is asserted without evidence.

**Overall V1 score: 7.5/10.** This is a subjective AI review assessment of methodological completeness, correctness, evidence and readiness, not an experimental model metric. Different phase scores are not directly comparable performance measurements.

**Disposition:** revisions required for the listed issues. Missing subtasks are the concrete omissions in the table; unobserved timestamps, economics and future deployment cannot be fabricated. Corrections and actual verification will be recorded separately in revision_v2.md.
