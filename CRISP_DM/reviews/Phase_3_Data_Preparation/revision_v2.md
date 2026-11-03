# V2 revision: Data Preparation

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: P1, P2; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Added full numeric/schema checks, unknown-category tests, source/notebook feature parity and a test that transformed validation values cannot alter training imputer/scaler statistics.

**Locations:** src/churn_inference.py; tests/test_review_contracts.py; original-12/13.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

12 tests passed, including original 3 tests; medians/scaler stay at training value 2 despite a validation value of 1e9. No model/feature redesign introduced.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

Validation function is copied into the standalone notebook without a parity guard; invalid bundle threshold, class order and probability-output guards lack tests.

Next correction: Test validator parity and exercise negative output/schema cases; record split membership hashes and feature schema without exposing customer IDs.
