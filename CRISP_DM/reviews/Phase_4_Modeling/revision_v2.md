# V2 revision: Modeling

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: M1, M2; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Set GridSearchCV error_score=raise; exported full grids, best fold std and train scores; saved runtime/data provenance and model parameters.

**Locations:** Notebook original-03, original-15, original-26.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

Both grids execute. Logistic CV AP 0.6627 (std 0.0109), train AP 0.6737; forest CV AP 0.6709 (std 0.0011), train AP 0.7689. Validation still selects logistic at 0.300.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

Training versus CV metrics are present but not interpreted, and the broad requirements file still cannot recreate the verified runtime exactly. Convergence warnings are not promoted to failures.

Next correction: Add model-diagnostic interpretation, a tested runtime version lock and explicit convergence-warning checks while keeping the same estimators, grids and selection rules.
