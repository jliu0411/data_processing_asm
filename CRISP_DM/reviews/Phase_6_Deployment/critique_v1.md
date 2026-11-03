# Critical Review 1: Deployment ? V1 original

Reviewer: Codex, GPT-6-based coding agent, acting as methodological and code reviewer. Exact backend model identifier is not exposed; no claim of Claude, GPT-5, academic credentials or independent reviewer status is made.
Review date: 2026-11-03 (America/Los_Angeles). This is the first review round in the current session.
Source state: [V1 original archive](../version_snapshots/V1_original.zip), [SHA-256 manifest](../version_snapshots/V1_manifest.json). Notebook cell references are zero-based.

## Scope and assessments

**Evidence inspected:** Notebook cells 26-27; deployment/app.py; scripts/predict_batch.py; reports/Deployment_and_Monitoring.md.

**Methodological completeness:** The pipeline and threshold are serialized and notebook sample equivalence is asserted. The app is clearly local, with no hosted deployment claimed.

**Code correctness:** CLI/app duplicate scoring logic, only check missing fields and resolve default model paths against the process working directory. CSV parsing occurs outside the app try block.

**Statistical validity:** Cross-version joblib compatibility is not established; saved monitoring references lack score distributions and category levels. Drift is a plan, not a running service.

**Reproducibility:** Seed 42, split rules and source URL are explicit. V1 lacks an exact runtime manifest and cached-input verification. The supplied artifact timestamp is historical execution evidence, not proof of execution in this review session.

**Documentation quality:** Phase intent is present, but specific evidence and unresolved gates below need explicit traceability. No student manual verification is inferred.

## Specific weaknesses and missing CRISP-DM subtasks

| ID | Severity | Evidence and issue | Required correction |
|---|---|---|---|
| L1 | High | Both inference entrypoints check column presence only; malformed numbers become missing/imputed and output probabilities lack contract checks. | Share schema/domain validation and scoring, reject malformed/nonfinite values, validate threshold/classes/output, and handle user-facing parse errors. |
| L2 | Medium | app.py uses Path(artifacts/models/...) and CLI uses the same relative string. Uploaded model is under reports/generated_artifacts/models. | Use project-root-relative resolution with explicit trusted artifact override and test the supplied bundle. |
| L3 | Medium | Cell 27 exports medians/prevalence but no category or score reference; bundle lacks runtime metadata. | Export versioned monitoring reference, unknown-category policy, ownership and rollback gates. |

Severity definitions: Critical invalidates results; High is a significant methodological/technical issue; Medium is a meaningful improvement; Low is minor documentation. No Critical issue is asserted without evidence.

**Overall V1 score: 5.5/10.** This is a subjective AI review assessment of methodological completeness, correctness, evidence and readiness, not an experimental model metric. Different phase scores are not directly comparable performance measurements.

**Disposition:** revisions required for the listed issues. Missing subtasks are the concrete omissions in the table; unobserved timestamps, economics and future deployment cannot be fabricated. Corrections and actual verification will be recorded separately in revision_v2.md.
