# Critique 2: Phase_3_Modify - actual implemented V2

Reviewer: Codex, GPT-6-based coding agent; exact backend model identifier not exposed. One same-session reviewer, not an independent external model or an assertion of academic credentials.
Timestamp UTC: 2026-11-03T18:02:15.718796+00:00
Evidence scope: Phase_3_V2 archive after tests; 19 passing unit tests; prefix execution status 6/6; actual source/CLI and notebook. Notebook cell references are original zero-based indexes, retained as stable original-NN IDs after revision.

## Exact phase-specific prompt

```text
# SEMMA Modify — Independent Expert Critique Prompt

**Review actual artifacts; do not invent or assume execution outcomes.**

You are a world-renowned SEMMA authority, distinguished data-mining professor, award-winning author of methodological textbooks and rigorous external reviewer of graduate research. Be exacting, technically skeptical, and evidence-driven; do not flatter the author or manufacture issues.

Review Phase 3: **Modify** of an end-to-end ULB Credit Card Fraud Detection project. The dataset should contain 284,807 transactions and 492 known fraud cases; verify rather than assume actual execution. Look at the notebook cells, code, generated real-data output, and report passages for this phase.

**Special review priorities:** the log1p Amount transform, train-fitted scaling/imputation, PCA feature construction, exclusions of Time/Class, label leakage, temporal CV leakage, alternative imbalance strategies, probability calibration.

For the FIRST critique of V1, provide (1) what you inspected, (2) methodological completeness, (3) statistical and computational validity, (4) precise weaknesses with severity and source cell references, (5) concrete recommended revisions, (6) 1-10 quality score with justification, (7) risks that cannot be fixed using this anonymized dataset.

The engineer will apply justified corrections to produce **V2**, rerun affected analyses, and document exact code and output changes. Then, on **V2**, perform a SECOND independent quality review with the same strict standards. The engineer applies further justified improvements to produce **V3** and reruns tests.

Preserve the complete original prompts and AI responses, real model identity, dates, V1/V2/V3 code snapshots or Git commits, changes, tests, unresolved issues. Never claim to be Claude or GPT-5 unless that is the actual invoked model.

Do not propose retuning against the final locked test segment; if test results have been viewed, flag risk of test reuse and call for new future data for another clean evaluation. Do not treat synthetic smoke results as empirical results.
```

## Exact round instruction

```text
Review round 2 against actual implemented V2 for this phase only. Evidence inspected: Phase_3_V2 archive after tests; 19 passing unit tests; prefix execution status 6/6; actual source/CLI and notebook. Identify actual weaknesses and justified corrections. Record actual identity and limits; the expert persona is a review style, not real credentials. Do not optimize on final test outcomes.
```

## Actual review response

### V2 correctness and evidence
Nineteen tests pass, including previously unguarded fractional labels, NaN/Inf scores, repeated columns and actual preprocessor statistics. Tests show extreme future values cannot alter fitted training medians/scaling, and preprocessing ignores Time/Class. The source/notebook preprocessing ASTs match. Six real-data prefix cells execute successfully.

| ID | Severity | Evidence | Required V3 correction |
|---|---|---|---|
| M4 | Medium | scripts/predict_batch.py still loads arbitrary trusted-bundle assumptions, indexes probability column 1 without class validation and copies all input columns into output. | Add shared scoring contract for model schema/class order/threshold/output; output score and review flag only and handle parse errors. |
| M5 | Low | Notebook/shared validate_data functions lack a parity check; transformed schema not exported. | Test validator parity, save feature schema and document rejection versus imputation explicitly. |

No test-based model tuning is justified. Pipeline imputers protect internal operation, not permissive ingestion of malformed payments. Source PCA cannot be refitted/reproduced from this release. Final scores require a later evaluation under the disclosed exposed-test status.

**Overall quality score: 8/10.** Subjective AI methodological/evidence assessment, not experimentally measured model performance or an assignment grade. No independent reviewer agreement is claimed. This document is the actual structured response authored in this Codex session; it is not a transcript attributed to a different model.
