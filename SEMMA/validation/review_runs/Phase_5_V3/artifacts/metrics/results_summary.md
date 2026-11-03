# SEMMA Credit Card Fraud — measured results

- Model: **LogReg_C0.1**
- Validation-selected threshold: **0.999812**
- Dataset: **284,807** rows, **492** fraud labels
- Test AP: **0.746075** vs prevalence baseline **0.001317**
- Test ROC-AUC: **0.981808**
- Test precision: **75.7143%**
- Test recall: **70.6667%**
- Test F1 / F2: **0.731034 / 0.716216**
- Test false positives / false negatives: **17 / 22**
- Fraction flagged by threshold: **0.123%**
- Top **0.5%** review queue: precision **22.4561%**, recall **85.3333%**, lift **170.55**
- Top **1.0%** review queue: precision **11.4035%**, recall **86.6667%**, lift **86.61**
- Test Brier model / baseline: **0.024062 / 0.001316**
**Evaluation status:** corrected fixed protocol on a previously exposed final time window; no fresh independent confirmation.

**Interpretive caution:** labels from historical anonymized transactions; no actual intervention, bank costs, real deployment, or causal impact measured.
