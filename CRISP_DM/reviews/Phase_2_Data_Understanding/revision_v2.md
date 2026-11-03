# V2 revision: Data Understanding

Date: 2026-11-03. Implementer/reviewer: Codex (GPT-6-based; exact backend ID unavailable), same session as Critique 1. No human sign-off is asserted.

## Response and actual changes

Original weaknesses: D1, D2, D3; see critique_v1.md for severities and source passages.

**Proposed solution and actual change:** Hashed cached inputs, validated all 21 source fields and domains, exported descriptive statistics, category counts, missingness context and numeric Spearman correlations; added dictionary.

**Locations:** Notebook original-05, original-09; reports/Data_Dictionary_and_Quality.md.

**Reason:** address evidence and validity gaps without changing the exposed-test model design. Each Critique 1 item is addressed above or carried forward explicitly below; future business/temporal evidence remains deferred.

## Execution and verification

Actual data: 7,043 rows, 21 columns, 0 duplicated IDs/full rows, 5,174 No and 1,869 Yes labels. All 11 missing totals are at zero tenure.

Full V2 notebook replay completed all 17/17 code cells on the real checksum-matched IBM CSV in a fresh local Windows kernel. Evidence: [execution status](../../validation/review_runs/V2/execution_status.json), [executed notebook](../../validation/review_runs/V2/executed.ipynb), [artifact recomputation](../../validation/review_runs/V2/artifact_validation.json). Twelve unit tests passed. Tests are automated; no student manual verification or Colab run is inferred.

The first attempted V2 run failed in original-26 because new metadata code incorrectly indexed Pipeline.get_params(deep=False). The code was corrected to named_steps['model']; [failed attempt](../../validation/review_runs/V2/attempt_1_failed/execution_status.json) is preserved. The subsequent full run passed. Original uploaded bundle incompatibility is a genuine observed deployment limitation, not hidden by notebook replay success.

## Remaining items for Critical Review 2

New descriptive artifacts are generated, but the notebook checkpoint still asks the reader to write observations instead of presenting the measured findings and correlation limitation.

Next correction: Add programmatically generated observations and a clearly labelled correlation/missingness interpretation; explicitly retain unknown source timing as unresolved.
