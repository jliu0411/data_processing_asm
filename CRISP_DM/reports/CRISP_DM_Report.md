# Telco Customer Churn Prediction Using CRISP-DM

*Graduate-level technical report | San Jose State University data mining project | Final editorial revision: November 3, 2026*

**Evidence basis.** This report describes the executed V3 notebook and canonical `artifacts/` outputs generated on November 3, 2026 at 16:46:54 UTC. Full-precision results remain in [summary.json](../artifacts/metrics/summary.json). Original uploaded artifacts and V1-V3 review snapshots are preserved. [REPORT_VALIDATION.md](REPORT_VALIDATION.md) maps numerical claims to evidence and identifies remaining verification steps.

## 1. Executive Summary

This project investigates whether customer attributes can help a telecommunications retention team prioritize human review. It applies all six CRISP-DM phases to the IBM Telco Customer Churn educational sample: **7,043 customers, 21 source columns and 1,869 churn labels (26.54%)**. The objective is classification and ranking of observed churn status; the available data does not establish a future prediction horizon or which customers can be persuaded to stay.

A training-prior baseline, balanced logistic regression and balanced random forest were evaluated using stratified partitions. **Logistic regression** was selected by validation average precision, with a validation-F2-selected threshold of **0.300**. On the original test partition, it achieved **ROC-AUC 0.8427**, **average precision 0.6334**, **precision 0.4335**, **recall 0.9332**, **F1 0.5920** and **F2 0.7584**. It detected 349 of 374 churn labels, missed 25 and produced 456 false positives. Accuracy of 0.6586 was below the baseline's 0.7346, illustrating the cost of a recall-oriented operating point.

The highest-risk 141 test customers contained 106 churn labels: **75.18% precision and 2.832-fold lift** relative to test prevalence. This is a separate hypothetical capacity-based policy from the threshold that flags 805 customers. Tenure, internet service and contract led validation permutation importance. Technical discrimination targets were met; business effectiveness, campaign economics and fairness acceptance remain unestablished.

The deployment deliverable is a tested **local scoring prototype**, with a serialized preprocessing/classifier bundle, CLI and Streamlit interface. Saved evidence confirms that V2 and V3 each completed all 17 code cells locally on real data, with 19 passing final automated tests. No public service or Google Colab execution is claimed. Full-data EDA and earlier result exposure limit strict holdout independence; later executions reproduce a frozen design rather than provide independent confirmations.

## 2. Introduction

Customer churn means a customer leaves a service relationship. A provider may want to identify accounts requiring attention, but a useful model must connect its output to a feasible decision. The question here is whether measured attributes concentrate observed churn labels sufficiently to inform a review queue. Predicting churn and proving that an intervention prevents churn are separate empirical tasks.

CRISP-DM organizes the work into Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation and Deployment. It suits this project because the value of a classifier depends on data validity, evaluation design and an operational workflow as well as algorithm choice. Iteration allows review findings to improve earlier phases. The phase structure follows [IBM's CRISP-DM overview](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=dm-crisp-help-overview).

This study compares a small set of linear and nonlinear candidates. It does not benchmark every classifier, estimate retention uplift or validate future-month performance. Its contribution is a documented experiment and local inference workflow with explicit evidence boundaries.

## 3. Phase 1 - Business Understanding

### 3.1 Determine business objectives and assess the situation

The proposed user is a retention team with limited outreach resources. The business objective is to prioritize accounts for human review, subject to consent, capacity and a later campaign evaluation. Proposed stakeholders are retention/customer success, marketing, finance, compliance, engineering and a data owner. These are role proposals; no real organization is claimed to have approved the system.

The available resource is a public static sample. Missing resources include timestamped account snapshots, campaign treatments/outcomes, approved contact capacity, intervention costs and retained customer margin. Consequently, the study cannot estimate realized profit or choose an economically optimal policy. A symbolic campaign value, `N * (delta * m - c)`, distinguishes audience size N, incremental retention effect delta, retained margin m and contact cost c. The financial and treatment-effect inputs are not measured here.

### 3.2 Define data mining goals and success criteria

The measurable task is binary classification of `Churn` (`Yes` = 1) and ranking by score. The notebook's original technical targets are average precision above the no-skill baseline and ROC-AUC above 0.70. Precision, recall, F1, F2, Brier score and top-decile concentration describe trade-offs rather than replace those targets after observing results.

Two policies remain separate. The research classification threshold maximizes validation F2, emphasizing recall. A hypothetical outreach queue instead takes the top 10% of scores. Neither establishes actual team capacity or campaign benefit. A score is a prioritization signal; it is not permission to contact a customer or an estimate of incremental response.

### 3.3 Produce the project plan and decision gates

| Stage or gate | Proposed accountable role | Evidence / current disposition |
|---|---|---|
| Data and timing audit | Data owner and analyst | Verified file/schema; prospective feature timing unknown |
| Model development | Analyst | Training-only CV and validation selection completed |
| Technical acceptance | Analyst | AP above baseline and ROC-AUC > 0.70; met for this split |
| Capacity and economics | Retention lead and finance | Approved volume, costs and incremental effects unavailable |
| Privacy and subgroup review | Compliance and analyst | Lawful use and agreed error tolerances pending |
| Operational release | Engineering and data owner | Compatible runtime and recovery planning; local demo only |

The plan proceeds through audit, deterministic preparation, partitioning, CV, validation selection, frozen evaluation, persistence and local inference. Temporal validation and a randomized pilot are future dependencies. Staffing and duration estimates require resources not supplied in this assignment. The principal risks are unknown feature/label timing, population shift, excessive workload, subgroup errors and incompatible runtimes; the proposed owners above must resolve them before operational use.

## 4. Phase 2 - Data Understanding

### 4.1 Acquisition, provenance and feature descriptions

The input is the [IBM source CSV](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv), from the [IBM sample project](https://github.com/IBM/telco-customer-churn-on-icp4d), also mirrored as the [Kaggle Telco dataset](https://www.kaggle.com/datasets/blastchar/telco-customer-churn). The acquired bytes match SHA-256 `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`. The [provenance record](../artifacts/metrics/data_provenance.json) records the input and official-hash match. A file hash establishes identity, not customer observation dates.

Each row represents one customer. The 21 source columns comprise 19 raw predictors, one identifier and one target. Predictors cover demographics/household indicators; tenure; phone and internet subscriptions; six add-on services; contract, paperless billing and payment method; and monthly/accumulated charges. `customerID` is used only for integrity checks. The [field dictionary](Data_Dictionary_and_Quality.md) documents every field and its caveats.

| Target class | Customers | Share |
|---|---:|---:|
| Churn = No | 5,174 | 73.46% |
| Churn = Yes | 1,869 | 26.54% |
| Total | 7,043 | 100.00% |

Source: [data quality summary](../artifacts/metrics/data_quality_summary.json). This imbalance makes majority-label accuracy an insufficient success measure.

### 4.2 Descriptive statistics and data quality

| Numeric field | Count before imputation | Mean | Median | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|
| Tenure, months | 7,043 | 32.37 | 29.00 | 0.00 | 72.00 |
| MonthlyCharges | 7,043 | 64.76 | 70.35 | 18.25 | 118.75 |
| TotalCharges after conversion | 7,032 | 2,283.30 | 1,397.48 | 18.80 | 8,684.80 |

Source: [numeric statistics](../artifacts/metrics/numeric_descriptive_statistics.csv). Charge values retain the sample's units; billing currency is not independently verified. Total-charge statistics exclude missing conversions and precede the zero-tenure replacement.

There are **zero duplicated customer IDs and zero duplicated full rows**. Eleven textual `TotalCharges` values become missing on numeric conversion, all at zero tenure. Raw null checks alone would miss this problem. Schema/domain validation checks nonblank IDs, known target categories, required predictors, nonnegative finite numerics, integer tenure and the binary senior indicator.

All three audited numeric fields have zero IQR-flagged observations in the [outlier audit](../artifacts/metrics/outlier_audit.csv). That result does not establish that every record is correct. No customers were removed merely for being extreme; semantic billing and timestamp checks would require source-system evidence.

### 4.3 Exploratory data analysis and relationships

**Figure 1. Churn distribution, tenure, charges and contract patterns**

![Churn counts, normalized tenure histograms, charge boxplots and contract rates](../artifacts/figures/eda_overview.png)

The normalized tenure histogram places more churn-label density at short tenures. The charge boxplot shows a higher median among churn-labeled customers, and month-to-month contracts have the highest observed contract-level churn rate. These descriptive contrasts do not isolate contract or pricing effects: tenure, service mix and other characteristics differ between groups.

The [segment table](../artifacts/metrics/segment_rates.csv) records 54.61% observed churn among month-to-month fiber-optic customers (2,128 customers), compared with 7.23% among two-year fiber-optic customers (429 customers). Month-to-month DSL customers have 32.22% observed churn (1,223 customers). These associations motivate investigation; they do not demonstrate that changing a contract or service prevents churn.

**Figure 2. Numeric Spearman correlations in the observed sample**

![Spearman correlations among tenure, monthly charges, total charges and senior indicator](../artifacts/figures/numeric_correlations.png)

Tenure and total charges have rank correlation **0.8892**; monthly and total charges have correlation **0.6380**. Accumulated charges therefore share substantial information with account age and billing level. This helps interpret redundancy and importance; it was not used to redesign predictors after test exposure. Source: [correlation matrix](../artifacts/metrics/numeric_spearman_correlation.csv).

### 4.4 Leakage and representativeness checkpoint

Original EDA used the full sample before splitting. Test results were also visible before later review rounds. Learned preprocessing, tuning and threshold selection exclude test rows, but these facts prevent a pristine holdout-independence claim. The review preserved the original seed, split, predictors, model grids and selection rules. Reexecution checks reproducibility, not fresh independent performance. Missing feature-capture and label timestamps also leave possible snapshot/outcome timing leakage unresolved.

## 5. Phase 3 - Data Preparation

### 5.1 Selection, cleaning, formatting and construction

All validated customer rows are retained. `customerID` and `Churn` are excluded from predictors. Charges, tenure and the senior indicator are converted to numeric. A blank `TotalCharges` value becomes zero only when tenure is zero; any remaining numeric missingness is median-imputed inside the training pipeline. Invalid numeric syntax or impossible domains are rejected at inference rather than silently accepted as valid scores.

`ActiveServiceCount` counts positive subscriptions across OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV and StreamingMovies. It requires no estimated statistics and ranges from zero to six. The feature table contains the original 19 predictors plus this constructed feature. No automatic feature selection, outlier deletion, dataset joins or synthetic resampling was performed. Imbalance is addressed through model class weights and suitable evaluation metrics.

### 5.2 Partitions and leakage prevention

| Partition | Customers | Role |
|---|---:|---|
| Training | 4,225 | Fit pipelines and conduct three-fold CV |
| Validation | 1,409 | Select candidate and F2 threshold |
| Test | 1,409 | Evaluate frozen selection; exposure caveats apply |

Stratified random splits use seed 42 and approximate 60%/20%/20% proportions. IDs do not overlap across partitions; [membership digests](../artifacts/metrics/split_integrity.json) preserve evidence without plaintext customer IDs.

A `ColumnTransformer` applies median imputation and standard scaling to numeric predictors, and mode imputation plus one-hot encoding to categorical predictors. Unseen categories follow the encoder's ignore policy, with batch diagnostics reporting them. Each classifier is inside a `Pipeline`, so learned preprocessing is refitted within each CV training fold. The final pipeline remains fitted on the training split; validation/test are not included in a final refit. This follows the containment pattern described in [scikit-learn's pipeline documentation](https://scikit-learn.org/1.8/modules/compose.html).

Tests compare standalone notebook functions with shared source, exercise the actual preprocessing definition on synthetic edge cases, and confirm that validation extremes cannot alter training medians/scaling. These tests establish code-contract evidence; their synthetic outputs are never reported as Telco model performance. [Feature-schema metadata](../artifacts/metrics/feature_schema.json) records the actual feature allocation.

## 6. Phase 4 - Modeling

### 6.1 Candidates and tuning rationale

The baseline is `DummyClassifier(strategy='prior')`, fitted on training labels. It assigns the training churn prevalence to every row; at threshold 0.5 it predicts the majority class. Its classification behavior is a majority baseline, but its probability score is not identically zero.

Balanced logistic regression supplies a regularized linear candidate. C is searched over 0.1, 1.0 and 10.0, with `max_iter=1500`. Random forest tests nonlinear relationships using 80 trees, balanced-subsample weights, maximum depth 8 or unrestricted, and minimum leaf size 2 or 6. Both use seed 42. No additional model family was implemented.

Stratified three-fold CV uses training data only. Average precision (AP) selects each candidate's hyperparameters; ROC-AUC is also recorded. AP summarizes precision-recall performance across thresholds and is not interchangeable with trapezoidal PR-curve area. Fit failures and convergence warnings are surfaced, and full grids/runtime versions are saved.

### 6.2 Cross-validation and validation results

| Model | Mean CV AP | CV AP SD | Mean CV ROC-AUC | Mean training-fold AP | Selected parameters |
|---|---:|---:|---:|---:|---|
| RandomForest | 0.6709 | 0.0011 | 0.8464 | 0.7689 | {'model__max_depth': 8, 'model__min_samples_leaf': 6} |
| LogisticRegression | 0.6627 | 0.0109 | 0.8471 | 0.6737 | {'model__C': 1.0} |

Source: [CV comparison](../artifacts/metrics/cv_model_comparison.csv). SD is variation across folds, not a confidence interval. The forest's larger training-versus-CV AP gap suggests greater overfitting, but does not alone decide model selection.

| Model | Validation AP | ROC-AUC | Accuracy | Precision | Recall | F1 | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|
| LogisticRegression | 0.6426 | 0.8363 | 0.7480 | 0.5166 | 0.7888 | 0.6243 | 0.1680 |
| RandomForest | 0.6331 | 0.8366 | 0.7544 | 0.5255 | 0.7727 | 0.6255 | 0.1603 |

Source: [validation comparison](../artifacts/metrics/validation_model_comparison.csv). Threshold-dependent values in this table use **0.5**, before the F2 search. Logistic regression wins the declared validation-AP rule despite forest leading CV AP and having slightly higher validation ROC-AUC. This small AP difference does not establish statistically significant superiority.

**Figure 3. Model ranking differs between CV and validation**

![Logistic regression and random forest average precision on CV and validation](../artifacts/figures/validation_model_comparison.png)

The plot uses saved CSV values without refitting. Selection follows validation AP, not whichever comparison gives a preferred result. Both axes start at zero to avoid magnifying small differences.

### 6.3 Classification threshold selection

After candidate selection, thresholds from 0.100 to 0.850 in increments of 0.025 are evaluated on validation. The rule maximizes F2 and breaks ties toward the higher threshold to reduce workload. F2 emphasizes recall. The selected threshold is **0.300**; validation F2 is **0.7391**, precision **0.4205**, recall **0.9118**, and 811 validation customers are flagged. Source: [threshold search](../artifacts/metrics/validation_threshold_search.csv).

**Figure 4. Validation F2 across classification thresholds**

![Validation F2 curve and selected threshold 0.300](../artifacts/figures/threshold_validation.png)

The marker identifies a research operating point, not an approved outreach capacity or economic optimum. Reusing validation for model and threshold selection makes its results optimistic. No test-derived threshold adjustment followed.

## 7. Phase 5 - Evaluation

### 7.1 Test metrics and baseline comparison

The frozen logistic pipeline and threshold are assessed on the original 1,409-row test partition, with 374 churn labels. The baseline uses its fitted training prior at threshold 0.5. Later review runs replay the frozen design; they are not additional independent holdouts.

| Metric | Selected model | Baseline |
|---|---:|---:|
| Accuracy | 0.6586 | 0.7346 |
| Precision | 0.4335 | 0.0000 |
| Recall | 0.9332 | 0.0000 |
| F1-score | 0.5920 | 0.0000 |
| F2-score | 0.7584 | 0.0000 |
| ROC-AUC | 0.8427 | 0.5000 |
| Average precision | 0.6334 | 0.2654 |
| Brier score | 0.1677 | 0.1950 |

Source: [V3 summary](../artifacts/metrics/summary.json) and [result sheet](../artifacts/metrics/results_summary.md). Lower Brier is better; the remaining listed metrics conventionally favor higher values. Baseline precision uses `zero_division=0` because it flags nobody. Its AP equals test prevalence, and ROC-AUC is 0.5 because it cannot rank rows.

Accuracy falls below the majority baseline while recall rises sharply. This represents a different decision trade-off, not superiority on every measure. AP/ROC-AUC describe ranking across thresholds, whereas F1/F2 and precision/recall describe the chosen operating point. Definitions follow [scikit-learn's evaluation reference](https://scikit-learn.org/1.8/modules/model_evaluation.html).

### 7.2 Confusion matrix, ROC and precision-recall curves

| Actual class | Predicted No | Predicted Yes |
|---|---:|---:|
| No | 579 true negatives | 456 false positives |
| Yes | 25 false negatives | 349 true positives |

**Figure 5. Frozen-threshold test errors and ranking curves**

![Test confusion matrix, ROC curve and precision-recall curve](../artifacts/figures/test_model_diagnostics.png)

The model detects 349/374 churn labels: 93.32% recall. Precision is 349/805 = 43.35%, because 456 of the 805 flagged rows are nonchurn labels. The flag rate is **57.13%**, a substantial hypothetical workload. False positives could consume capacity or generate unnecessary offers; false negatives could omit customers who leave. Their monetary consequences are unknown. Useful discrimination does not establish campaign effectiveness. [ID-free predictions](../artifacts/metrics/test_predictions.csv) and [confusion counts](../artifacts/metrics/test_confusion_matrix.json) enable recomputation.

### 7.3 Calibration and probability interpretation

**Figure 6. Test score calibration diagnostic**

![Mean predicted score versus observed churn proportion in quantile bins](../artifacts/figures/test_calibration.png)

Brier improves from 0.1950 to 0.1677, but the calibration curve lies below the ideal diagonal. In the highest quantile bin, mean score is **0.8627** and observed churn is **0.7386** across 176 customers. Another bin has mean score **0.6423** versus observed rate **0.3352**, also across 176 customers. The [bin table](../artifacts/metrics/test_calibration_bins.csv) demonstrates overprediction in the evaluated bins. Class weighting is a reason to scrutinize calibration, not a proven sole explanation for this gap. No recalibration is fitted on the exposed test; future calibration requires separate suitable data.

### 7.4 Important predictors and error analysis

**Figure 7. Validation permutation importance for the selected model**

![Mean validation AP decrease when each predictor is permuted](../artifacts/figures/permutation_importance.png)

Importance was computed on validation before test diagnostics, using AP and three repeats. Mean AP decreases are **0.2358 for tenure**, **0.1149 for InternetService** and **0.0656 for Contract**. TotalCharges and MonthlyCharges follow at 0.0437 and 0.0234. Error bars show repeat SD, not causal uncertainty. Correlated predictors share information, and an importance magnitude does not indicate association direction or intervention effect. Source: [importance CSV](../artifacts/metrics/validation_permutation_importance.csv).

| Test contract group | Customers | Churn labels | True positives | False negatives | False positives | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Month-to-month | 773 | 329 | 326 | 3 | 378 | 0.9909 |
| One year | 300 | 36 | 23 | 13 | 76 | 0.6389 |
| Two year | 336 | 9 | 0 | 9 | 2 | 0.0000 |

Source: [subgroup diagnostics](../artifacts/metrics/subgroup_check.csv). High aggregate recall conceals failure to identify all nine churn labels in the two-year-contract subgroup. Its descriptive Wilson recall interval is 0.0000 to 0.2991, reflecting limited positive-label support. Recorded female/male groups have recall 0.9326/0.9337 and precision 0.4523/0.4152; similar recall alone cannot establish fairness. These comparisons are descriptive, unadjusted for multiplicity, and cover only a subset of relevant groups.

### 7.5 Uncertainty diagnostics and top-decile targeting

The V3 notebook resamples paired test labels/scores 500 times with seed 42, keeping the model and threshold fixed. Top-decile membership is reranked within each draw.

| Metric | Conditional 95% lower bound | Conditional 95% upper bound |
|---|---:|---:|
| Accuracy | 0.6331 | 0.6828 |
| Precision | 0.3952 | 0.4673 |
| Recall | 0.9053 | 0.9556 |
| F1-score | 0.5536 | 0.6230 |
| F2-score | 0.7251 | 0.7841 |
| ROC-AUC | 0.8195 | 0.8644 |
| Average precision | 0.5812 | 0.6856 |
| Brier score | 0.1562 | 0.1792 |
| Top-decile precision | 0.6809 | 0.8264 |
| Top-decile lift | 2.5334 | 3.1771 |

Source: [bootstrap intervals](../artifacts/metrics/test_conditional_bootstrap_intervals.csv). These percentile intervals assume IID rows and capture conditional test-sampling variability. They omit retraining/selection variability, prior test exposure, future drift and intervention uncertainty; they are not prospective guarantees.

The highest-risk **141 customers contain 106 churn labels**, yielding precision **0.7518** and lift **2.832** relative to test prevalence 0.2654. This is concentration of observed labels, not incremental retention uplift. A hypothetical queue restricted to the highest tenth is more selective than flagging every score above 0.300, but actual capacity and campaign effects remain untested.

### 7.6 Success criteria and next steps

The original technical targets are met: AP 0.6334 exceeds baseline 0.2654, and ROC-AUC 0.8427 exceeds 0.70. Persistence/local scoring have automated evidence. Business success is **not demonstrated**: there are no contact costs, randomized retention outcomes, approved capacity or prospective validation. The next step is better temporal evidence and a controlled human-reviewed pilot design, not a production launch based on this exposed split.

## 8. Phase 6 - Deployment

### 8.1 Saved pipeline, prediction interface and architecture

The [canonical joblib bundle](../artifacts/models/churn_bundle.joblib) contains the fitted sklearn preprocessing/classifier pipeline, threshold, raw/engineered schemas, parameters, source hash, training category levels and runtime metadata. Deterministic feature construction occurs immediately before pipeline inference. Both interfaces use the same [validation/scoring module](../src/churn_inference.py).

```text
Trusted local bundle + raw CSV predictors
  -> schema/domain checks and predictor selection
  -> deterministic service-count / total-charge handling
  -> fitted imputer, scaler and encoder
  -> logistic regression score
  -> frozen threshold -> probability + review flag
  -> human review with separate campaign approval
```

CLI and Streamlit require all 19 raw predictors, discard extra columns from scoring and output no IDs. Checks reject malformed/nonfinite/negative numerics, invalid senior/tenure values, unsupported schemas, class order, thresholds and probabilities. Unknown string categories follow the encoder policy and appear in batch diagnostics. Parse/load/score errors are surfaced. Only trusted joblib files may be loaded, because deserialization can execute code. [Sklearn's persistence guidance](https://scikit-learn.org/1.8/model_persistence.html) also explains why compatibility across versions cannot be assumed.

The [three-row inference demo](../artifacts/metrics/inference_demo.csv) has scores **0.8113, 0.1135 and 0.5253**, with flags **True, False and True**. Recorded reload/direct checks agree. These demonstration rows come from the existing sample, not independent new-customer validation.

### 8.2 Dependencies, reproducibility and validation

The observed local runtime is Python 3.14.0, sklearn 1.8.0, NumPy 2.4.2 and pandas 2.3.3; [metadata](../artifacts/metrics/runtime_versions.json) and [observed direct versions](../requirements-validated-local.txt) supply details. This is not a complete transitive lock or a verified Colab environment.

The original uploaded sklearn 1.6.1 bundle fails in 1.8.0 with an unavailable `_RemainderColsList`. Its bytes remain unchanged. An [isolated check](../validation/review_runs/legacy_bundle_validation.json) under Python 3.13.14/sklearn 1.6.1 reproduces its saved sample predictions and all 1,409-row test metrics. The canonical V3 bundle was regenerated locally with the unchanged training design; incompatible loading now stops with an actionable message.

Saved V2/V3 fresh-kernel records each confirm 17/17 code cells on real data. The final [JUnit record](../validation/review_runs/V3/unit_tests.xml) reports 19 tests with no failures, errors or skips. Coverage includes feature/validator parity, training-statistic isolation, invalid inputs/bundles and actual bundle loading in Streamlit AppTest. Full browser upload interaction, student manual inspection and Google Colab execution remain unverified. The deliverable is a working local demonstration, not a hosted production service.

### 8.3 Monitoring, maintenance and project review

The [monitoring reference](../artifacts/metrics/monitoring_reference.json) records training category levels, numeric missingness, score quantiles, flag rate and proposed owners. In-sample references support descriptive drift comparisons, not performance claims. Engineering would check schema, invalid/unknown rates, volume and compatibility; analyst/data-owner reviews would examine score shifts; retention/compliance would review capacity and mature-label subgroup outcomes. No operational monitor is running and numerical drift tolerances are not approved.

Schema/runtime failures should stop scoring. Distribution shifts should trigger investigation, while mature labels are necessary to detect performance/concept drift. Retraining requires timestamped inputs, predeclared temporal evaluation, versioned data, human approval and rollback. [Deployment and Monitoring](Deployment_and_Monitoring.md) documents the local contract.

Two sequential Codex reviews per phase produced 12 critiques and V2/V3 corrections, including a preserved metadata-code failure and successful fix. [Review records](../reviews/CRISP_DM_Final_Review_Summary.md) distinguish subjective AI quality scores from experimental metrics. These are same-session reviews, not independent Claude/GPT-5 sessions or student sign-off. Original source snapshots remain available.

## 9. Findings and Discussion

Logistic regression is selected because it has the highest validation AP; forest leads CV AP, so logistic regression does not dominate every comparison. The selected model ranks labels better than the prior baseline and detects most positive labels at the research threshold, while accepting many false positives and missing a small but important contract subgroup.

Tenure, internet service and contract are the leading permutation signals, consistent with observed account/service patterns. Segment differences suggest where to investigate customer experience, but do not identify effective treatments. Correlated tenure and accumulated charges make a single-factor explanation inadequate. Score overprediction limits direct financial interpretation.

Top-decile concentration is more relevant to a constrained review queue than assuming the F2 threshold is manageable. Even a selective queue may target customers who would leave regardless of contact, or customers who would stay without an offer. Randomized intervention evidence is needed to distinguish those cases.

## 10. Limitations

- **Historical educational population:** this static sample is not a current operational cohort. Acquisition date does not establish customer observation dates or present-day representativeness; the observation period is unverified.
- **Limited history and timing:** there are no longitudinal account trajectories, feature-capture timestamps or established future outcome horizon. Some snapshot fields may overlap the outcome process.
- **Selection and transfer:** the sampling mechanism, geography and source-system coverage are not established. One dataset and random split cannot demonstrate performance at another provider or period.
- **Evaluation exposure:** full-sample EDA preceded splitting and results were visible before review. Replay cannot restore independence; validation reuse adds selection optimism.
- **Imbalance and subgroup support:** high aggregate recall hides the two-year-contract misses. Recorded gender has limited representation and the audit is incomplete; no fairness acceptance follows.
- **Probability and uncertainty:** calibration bins show overprediction. Conditional intervals omit model-development and temporal uncertainty; class weighting does not guarantee calibrated probabilities.
- **Business and operational evidence:** treatment effects, consent, costs, approved capacity and operating behavior are unavailable. There is no public endpoint, live monitor validation or completed Colab/manual verification.

## 11. Recommendations

1. **Use ranking for human review in an approved pilot.** A capacity-limited queue is a policy choice; the top-decile result supports investigating prioritization, not forecasting customers saved. Do not assume the research threshold matches staffing.
2. **Track errors and workload together.** Review false positives/flag volume alongside recall, and investigate long-contract misses using additional data without tuning on this exposed test. Agree subgroup tolerances and escalation responsibilities first.
3. **Measure intervention effects separately.** Randomize eligible customers to an approved treatment/control design and measure incremental retention and costs. Consent, margin and policy assumptions require business-owner evidence.
4. **Collect temporal data.** Obtain feature snapshots preceding a defined outcome horizon, contract transitions, service incidents and intervention logs under lawful access. Predeclare future evaluation; do not search silently for a favorable split.
5. **Improve probabilities and robustness on development data.** Investigate calibration using separate suitable data and extend training-only validation when justified. Additional algorithms cannot repair unknown timing or representativeness.
6. **Release with a compatible governed runtime.** Retain model/data hashes, schemas and rollback artifacts; establish monitoring ownership and mature-label evaluation before retraining. Complete Colab and human checks before course submission and public claims.

## 12. Conclusion

CRISP-DM connected a constrained retention question to an auditable experiment and local scoring prototype. Logistic regression achieved test AP 0.6334 and ROC-AUC 0.8427; threshold 0.300 emphasized recall at the cost of precision and workload. Top-decile precision of 75.18% shows useful label concentration, while calibration and subgroup diagnostics reveal limits a headline score would conceal.

The project meets its original technical ranking targets within the disclosed evaluation scope. Better temporal evidence and an approved controlled campaign evaluation are the next defensible steps. Retained customers, financial return, fairness acceptance and production readiness are not yet demonstrated.

## 13. References

- IBM. [Telco sample project](https://github.com/IBM/telco-customer-churn-on-icp4d) and [exact CSV input](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv).
- Kaggle. [Telco Customer Churn mirror](https://www.kaggle.com/datasets/blastchar/telco-customer-churn).
- IBM. [CRISP-DM Help Overview, SPSS Modeler 18.6](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=dm-crisp-help-overview). Official indexed reference; automated full-page retrieval was restricted during editorial validation.
- Scikit-learn 1.8 documentation. [Pipelines](https://scikit-learn.org/1.8/modules/compose.html), [evaluation metrics](https://scikit-learn.org/1.8/modules/model_evaluation.html), and [model persistence](https://scikit-learn.org/1.8/model_persistence.html).
- Project primary evidence. [Executed V3 notebook](../notebooks/01_CRISP_DM_Telco_Churn.ipynb), [artifact audit](../validation/review_runs/V3/artifact_validation.json), [six-phase review](../reviews/CRISP_DM_Final_Review_Summary.md), and [report validation](REPORT_VALIDATION.md).
