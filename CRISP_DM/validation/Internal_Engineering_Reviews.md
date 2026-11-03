# Internal engineering review, distinct from the assignment's GPT-5/Claude critique requirement

**Reviewer:** GPT-6 assistant creating this bundle; **not** a GPT-5 or Claude reviewer. The following are actual static review and synthetic smoke-test findings, not evidence of independent academic critique.

## Iteration 1 — initial notebook and test

- Implemented all CRISP-DM phases as one Colab notebook, with sklearn preprocessing held in CV pipelines and an untouched test split.
- Ran three synthetic-only `pytest` unit tests; all passed.
- Executed the entire notebook with a generated synthetic fixture. **Failed in EDA:** `sns.countplot()` raised `ValueError: Invalid RGBA argument: None` under the installed library combination. This was a compatibility issue, not a statistical failure.
- Correction: replaced seaborn plots with native Matplotlib plotting APIs, preserving the same exploratory content.
- Retested: all notebook cells executed end-to-end on the synthetic fixture.

## Iteration 2 — second adversarial engineering pass

- Critical observation: an end-to-end runnable notebook without a discussion of outliers and predictor importance could fail a graduate-level methodology completeness review.
- Correction: added Phase 2 IQR anomaly audit, with explicit decision not to delete extremes merely for being flagged.
- Correction: added validation-only permutation importance, including caveats about correlated variables and interpretation. The held-out test is not used to rank/select features.
- Correction: removed unnecessary plotting library coupling and used broadly portable Matplotlib tick labels.
- Correction: added optional Colab artifact packaging for reproducible GitHub delivery.
- Required final confirmation: rerun the revised notebook on a synthetic test fixture and separately run the **actual IBM dataset in Google Colab**. Genuine GPT-5/Claude critiques for all six phases remain outstanding and are documented in `reviews/`.

## Important limits

The synthetic fixture is made-up test data for exercising code paths and must not be cited for research metrics, dashboard screenshots, or a Medium article. No real-dataset test scores, pretrained model, published article or recorded video are supplied in this bundle.
