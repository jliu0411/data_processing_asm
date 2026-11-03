# V2 revision: Deployment

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: L1, L2, L3; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Shared validation/scoring for app and CLI, root-relative artifact resolution, parse/error handling, runtime metadata and training category/missingness references.

**Locations:** src/churn_inference.py; deployment/app.py; scripts/predict_batch.py; original-26/27.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

V2 bundle reload/direct-score equivalence passes and CLI scores five real rows from an alternate cwd. The original uploaded sklearn 1.6.1 bundle FAILS in local sklearn 1.8.0: missing _RemainderColsList.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

Actual cross-version loading failure is unresolved; app fallback can select the incompatible old bundle. Monitoring still lacks score distribution, operational action thresholds and clear owners.

Next correction: Validate the old bundle in an isolated matching sklearn runtime; produce a compatible final bundle, actionable version errors, training score reference and proposed owner/response gates.
