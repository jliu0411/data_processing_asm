# V2 revision: Evaluation

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: E1, E2, E3; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Corrected unbiased-holdout wording; saved ID-free per-row test evidence, confusion counts, technical acceptance and all subgroup denominators.

**Locations:** Notebook original-20 through original-24; reports section 5.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

Independent recomputation matches all saved test metrics to 1e-12. V2 agrees with uploaded values, with only 1.42e-15 Brier difference. Confusion counts 579/456/25/349.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

No conditional uncertainty intervals or calibration-bin counts exist yet. Two-year-contract recall is 0 with only 9 positive labels; total group n=336 fails to communicate sparse outcome support.

Next correction: Bootstrap fixed predictions only; export bin counts and per-group TP/FP/FN/TN, outcome-support warnings and descriptive Wilson intervals. Do not alter model/threshold.
