# Data dictionary and audit interpretation

Unit: one customer in the IBM educational snapshot. `Churn` is the observed Yes/No label; its observation horizon and feature capture times are unavailable. `customerID` is an integrity key, excluded from predictors and exported scores. There is no join with another dataset.

| Field | Meaning / source representation | Model treatment / caveat |
|---|---|---|
| customerID | Customer identifier | Unique, nonblank integrity key; excluded |
| Churn | Customer churn label Yes/No | Yes=1; no missing/unknown labels accepted |
| gender | Recorded Female/Male category | One-hot; descriptive subgroup diagnostic; limited representation |
| SeniorCitizen | Recorded 0/1 indicator | Numeric; do not infer exact age |
| Partner | Partner Yes/No | One-hot |
| Dependents | Dependents Yes/No | One-hot |
| tenure | Months with provider | Nonnegative integer; scaled |
| PhoneService | Phone subscription Yes/No | One-hot |
| MultipleLines | Yes/No/No phone service | Preserve distinct structural category |
| InternetService | DSL/Fiber optic/No | One-hot |
| OnlineSecurity | Yes/No/No internet service | One-hot; positive service contributes to count |
| OnlineBackup | Yes/No/No internet service | One-hot; positive service contributes to count |
| DeviceProtection | Yes/No/No internet service | One-hot; positive service contributes to count |
| TechSupport | Yes/No/No internet service | One-hot; positive service contributes to count |
| StreamingTV | Yes/No/No internet service | One-hot; positive service contributes to count |
| StreamingMovies | Yes/No/No internet service | One-hot; positive service contributes to count |
| Contract | Month-to-month/One year/Two year | One-hot; association is not a treatment effect |
| PaperlessBilling | Yes/No | One-hot |
| PaymentMethod | Electronic/mailed check or automatic bank/card | One-hot |
| MonthlyCharges | Monthly billed amount | Finite, nonnegative; billing currency not independently verified |
| TotalCharges | Accumulated charges, source text | Convert to numeric; blank+zero tenure -> 0; otherwise fold median |
| ActiveServiceCount | Constructed count of six Yes add-ons | Deterministic 0-6; correlated with source services |

Schema meanings are project interpretations of the supplied sample columns, not independently verified source-system semantics. Runtime exports contain observed dtypes, category counts, numeric descriptive statistics, conversion missingness, IQR flags, class counts and correlations. Missing numeric conversions are distinguished from raw nulls. IQR flags do not automatically justify deleting customers; this project retains them.

The original EDA inspected all rows before splitting. No new feature-selection decisions are made from the exposed test data in this review. Unknown scoring categories use the fitted encoder's ignore policy; strict known categories are required for the training source. Malformed numeric input is rejected rather than silently imputed. The static educational population does not establish representativeness, temporal freshness, consent, label timing or suitability for deployment.
