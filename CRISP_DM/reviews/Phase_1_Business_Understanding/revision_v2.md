# V2 revision: Business Understanding

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: B1, B2; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Separated F2 research threshold from hypothetical 10% capacity; added proposed gate owners, dependency plan and symbolic N*(delta*m-c) economics without fabricated inputs.

**Locations:** Notebook original-01 and report Review V2 evidence/acceptance section.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

The replay reports 805 threshold flags; top decile remains 141 customers. Technical acceptance flags pass; business and release gates remain unapproved.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

Acceptance status is exported but the business phase still lacks an explicit risk-to-owner response register and a concrete go/no-go table.

Next correction: Add residual-risk owners and show the two pre-existing metric gates alongside unavailable business inputs; do not introduce post-hoc numerical hurdles.
