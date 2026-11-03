# Deployment and monitoring plan — CRISP-DM Phase 6

## Prototype demonstrated

The notebook fits a scikit-learn pipeline, saves `artifacts/models/churn_bundle.joblib`, reloads it, and checks numerical equivalence on sample predictions. `deployment/app.py` and `scripts/predict_batch.py` score uploaded/raw CSVs and output only risk scores and review flags, not customer identifiers. This is a **working local proof of concept only**, not a hosted production service.

## Architecture

```
User-authorized CSV (validated required fields)
  -> deterministic feature engineering (src/churn_features.py)
  -> trained sklearn ColumnTransformer (impute/scale/encode)
  -> fitted classifier (predict_proba)
  -> validation-chosen threshold
  -> risk_probability and review_flag
  -> human review / authorized outreach process
```

## Production requirements and controls

1. **Input contracts:** enforce expected schema, type, controlled category vocab, maximum file sizes and allowed values. Reject unexpected columns if privacy-sensitive; validate numeric ranges and business-specific freshness.
2. **Safety:** model files are deserialized with `joblib.load`, which can run arbitrary code. Only load artifacts created in your trusted build process; use checksum/signatures, least-privilege deployment and isolated execution.
3. **Privacy:** no customer identifiers in saved scores by default, restrict access, encrypt traffic and artifacts, retention limits, delete raw uploads after inference.
4. **Monitoring:** daily batch counts, missing/invalid fractions, unknown categories, risk histogram and flag rate; weekly population drift, operational capacity, errors and latency; monthly/bimonthly outcome-lagging precision and recall once labels mature; segmented outcome reviews.
5. **Retraining:** require a new timestamped dataset, train/validation/test partition preserving time ordering, reproducible versioning, predeclared guardrails, human approval and rollback.
6. **Experiment:** randomized treatment/control retention campaign to estimate incremental retention benefit rather than assuming correlation implies actionable effect.
7. **Escalation:** turn off automated flag-based actions on schema break, unexplained drift, unacceptable group errors, or delivery issues.

## Deliverable status

Prototype code: supplied. Live endpoint: **not deployed**. Uploaded real-data model and performance artifacts: available under `reports/generated_artifacts/`. Review replay outputs are separate under `validation/review_runs/`. No claim of production readiness is made.


## Review V2: local execution contract

Both CLI and Streamlit call `src/churn_inference.py`. Model paths resolve from the project root, independent of the shell working directory; `--model` (CLI) or `TELCO_MODEL_PATH` selects an explicit trusted bundle. Default lookup prefers `artifacts/models/churn_bundle.joblib`, then the supplied `reports/generated_artifacts/models/churn_bundle.joblib`. No user-uploaded model files are accepted.

Inputs require all 19 raw predictors. Extra columns, including ID/label fields, are discarded before prediction. Numeric syntax, finite/nonnegative values, integer tenure and 0/1 senior indicator are checked. Blank total charges are allowed; deterministic features and fold-fitted imputers retain the notebook policy. Unseen string categories use the trained encoder's ignore policy. Probability shape/range, class order, feature schema and threshold are validated. CSV parsing and scoring errors are surfaced by the app.

The bundle records new-run runtime versions and data hash; the uploaded older bundle may lack them. Successful loading in a different runtime does not prove cross-version numerical equivalence. The model is still executable joblib serialization and must be trusted.


## Review V3: measured compatibility and monitoring status

The final canonical bundle (`artifacts/models/churn_bundle.joblib`) was regenerated under local sklearn 1.8.0 with the unchanged training design and passed reload/direct prediction equivalence, actual-row CLI checks and Streamlit AppTest loading. The older uploaded bundle requires sklearn 1.6.1: loading failed in 1.8.0, then succeeded unchanged in an isolated Python 3.13.14/sklearn 1.6.1 environment. Saved sample predictions and all 1,409-row test metrics matched. See `validation/review_runs/legacy_bundle_validation.json` and the observed local/legacy version files. Loading now stops on version warnings with an actionable error; no serialized sklearn internals are patched.

Shared scoring rejects malformed/nonfinite/negative numeric inputs, missing fields and invalid bundle contracts. The app displays batch missing/unknown-category fractions. Metadata includes training category levels, missing fractions, score quantiles and flag rate, plus proposed owners and response rules. These in-sample references describe drift baselines, not validation performance. Schema/numeric/runtime failures stop scoring immediately; numerical drift or group-error tolerances require owner approval and remain unset. Retraining is not automatic: obtain timestamped inputs, mature labels, a frozen acceptance plan, human approval and rollback support.

AppTest verified model loading and initial rendering; shared scoring/CLI exercised real CSV rows. Full browser upload interaction, Colab execution, hosted serving and operating controls were not manually verified. No public endpoint exists.
