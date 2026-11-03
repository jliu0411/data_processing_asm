# SEMMA Credit Card Fraud Detection — Detailed Project Report

**Document status:** verified corrected V3 local real-data execution; all 15 code cells passed and 31 automated tests passed. Two same-session Codex critique/revision rounds per phase are recorded. Original uploaded test results were exposed; this is not a fresh independent test. Colab, student manual inspection and any specifically required external-model review remain separate.

## 1. Executive summary

This project applies the **Sample, Explore, Modify, Model, Assess (SEMMA)** data-mining methodology to the University Libre de Bruxelles Machine Learning Group's anonymized card transaction data. The original ULB/Kaggle dataset contains **284,807 transactions and 492 fraud cases**, a **0.17275% positive rate**. The prediction problem is not ordinary balanced classification: an accuracy-maximizing classifier could label nearly all payments legitimate and still appear excellent. The project consequently prioritizes average precision (AP), detection recall, false-positive review workload, precision at a fixed analyst capacity, calibration, and time-aware assessment.

Selected **LogReg_C0.1**, validation AP **0.755406**, with exact frozen threshold **0.9998121282467486** (approximately 0.999812). Test AP **0.746075**, precision **75.7143%**, recall **70.6667%**, false positives **17**, false negatives **22**. Use the exact saved threshold for inference; display rounding is not a policy change.

**Principal recommendation:** use the fitted scores as an educational ranking demonstration, not as a real-time fraud-blocking system. Any operational rollout would require new chronological validation, feature-provenance access, calibrated uncertainty, human review, independent outcome tracking, cost inputs, and governance.

## 2. Problem statement, business context and reproducibility

A payment-processing institution must decide which transactions need additional investigation. Fraud labels are rare; every flagged genuine payment may incur a review cost or customer inconvenience, while a missed fraudulent payment may cause direct or indirect harm. Without measured review costs and loss severity, an arbitrary probability threshold cannot be called financially optimal. We therefore compare ranking performance and practical queue sizes rather than claiming return on investment.

The project uses an executable Jupyter notebook and sklearn pipelines with seeds and an explicit 60%/20%/20% time-ordered partition. The data source, file SHA-256, split sizes and execution time are saved to auditable metric files. The dataset's 28 PCA-transformed variables are not interpretable business attributes; neither individual card IDs nor original pre-PCA data are provided.

**Predeclared educational targets:** test AP at least **0.10** and recall of at least **0.40** when reviewing the top **0.5%** of test transactions by model score. These are learning-oriented benchmarks, not validated risk-team service-level agreements. Evaluation must state whether targets were reached, rather than changing them after viewing test results.

## 3. SEMMA Phase 1 — Sample

### 3.1 Data scope and sampling rationale

Original source: [Kaggle — Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud); publicly accessible CSV mirror described in TensorFlow's [imbalanced classification tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data). `Class=1` is fraud, `Class=0` legitimate. The original `Time` is seconds since the first transaction; there are no actual timestamp dates. `V1`–`V28` are PCA features; `Amount` is a raw amount without a stated currency unit in this project.

A random subsample would discard most of the already-rare positive class. Therefore, the complete labeled data are kept for training/validation/test, while a **25,000-row training-period-only exploratory sample** makes descriptive work tractable. The notebook records its realized fraud prevalence and exact row count; figures may use the full train period when practical.

### 3.2 Temporal partition design

Transactions are stably sorted on `Time`, keeping equal-time records in the same partition. The oldest 60% become **training**, the next 20% **validation**, and latest 20% the locked **test**. This is not stratified because preserving temporal order takes precedence over equalizing fraud rates. Time-period prevalence and label counts are recorded separately for reproducibility. The test set must be opened only after CV, model selection and threshold selection are frozen. `Time` is not used as a model feature.

| Period | Rows | Fraud | Fraud rate | First Time | Last Time |
|---|---:|---:|---:|---:|---:|
| train | 170,888 | 360 | 0.210664% | 0 | 120396 |
| validation | 56,957 | 57 | 0.100075% | 120397 | 145247 |
| test | 56,962 | 75 | 0.131667% | 145248 | 172792 |

Strict timestamp grouping adjusts nominal 60/20/20 counts. Time=120396 remains entirely in training; validation starts at 120397. Original uploaded row-cut results remain separate. Source: [temporal splits](../artifacts/metrics/temporal_splits.csv).

### 3.3 Risks

The dataset contains just two days. Since pseudonymous cardholder and transaction identifiers are unavailable, it is impossible to group by cardholder or prove the absence of duplicated payment events. Exact duplicate rows are audited but not blindly dropped, as two records with identical anonymized values need not be the same event.

## 4. SEMMA Phase 2 — Explore

### 4.1 Audit

Audit numeric schemas, missingness, non-finite values, duplicated rows, target counts, amount distribution and high-magnitude transformed components. The notebook rejects non-finite input, unexpected labels, and negative `Amount`, rather than silently resolving integrity problems. It reports possible duplicate observations without assuming they are fraudulent or redundant.

Training audit: **170,888 rows**, **360 fraud labels**, **zero missing cells**, **640 exact full-row duplicates**, and **5,263 repeated model feature vectors excluding Time/Class**. No rows were automatically removed. The 25,000-row random EDA sample contains 62 fraud labels (0.248%), versus 0.210664% in the full training period. Raw Amount fraud mean/median are 111.5767/11.385, compared with genuine 87.2851/21.9; high means do not imply higher fraud medians. V17 has the strongest absolute training Pearson target association (0.4129), followed by V14 (0.3456). These are anonymous correlations, not named behavioral causes.

Sources: [training audit](../artifacts/metrics/training_explore_audit.json), [amount audit](../artifacts/metrics/training_amount_audit.csv), [sample comparison](../artifacts/metrics/sample_representativeness.csv).

### 4.2 Descriptive findings and visualizations

The notebook creates `artifacts/figures/explore_overview.png`, containing: training-period class counts on a log scale, the distribution of `log(1+Amount)` by label, fraud rates in consecutive training-period quartiles, and absolute Pearson correlations between anonymized components and `Class`.

**Figure 1. Training-only class balance, amounts, time quartiles and anonymous associations**

![Training-only class balance, amounts, time quartiles and anonymous associations](../artifacts/figures/explore_overview.png)

The class-count chart uses a log scale. Amount distributions and anonymous associations use the full training period; descriptive sample statistics are exported separately. High Amount/PCA extremes are flagged for inspection rather than deletion. Training time quartiles show this short sample only, not seasonality.

### 4.3 Outliers and bias

Fraudulent payments can have atypical feature signatures. Removing outliers solely because they are rare may remove the important positive examples. Audits instead flag unusual values for interpretation. Coverage bias is unavoidable: one geographic and historical source does not represent the present global card population.

## 5. SEMMA Phase 3 — Modify

### 5.1 Feature selection and transformation

For modeling, retain `V1`–`V28` and `Amount`. Exclude the `Class` label and `Time`, the latter because it is elapsed seconds from a source-specific start and therefore extrapolates awkwardly under chronological testing. For numeric PCA features, a pipeline imputes missing input medians and standardizes using **train-only fitted parameters**. `Amount` undergoes median imputation, fixed `log1p` transform and train-fitted scaling, addressing strong amount skew without deleting extremes.

All preprocessing occurs inside sklearn pipelines fitted within each train-only cross-validation fold. This controls **fitted-statistic leakage** across fold boundaries and to held-out data. The original dataset is audited for completeness and possible duplicates; no unverified oversampling or duplication is performed.

### 5.2 Imbalance handling and shortcomings

Logistic regression applies inverse-frequency `class_weight='balanced'`; random forest uses `class_weight='balanced_subsample'`. These weighting mechanisms favor missed-fraud detection but may produce poorly calibrated fraud probability estimates. Calibration must be assessed separately from ranking quality. Neither SMOTE nor other synthetic minority generation is used; their absence is intentional in this temporal experiment, not an omission.

## 6. SEMMA Phase 4 — Model

### 6.1 Candidate estimators

- **Dummy classifier:** predicts the training fraud prevalence; basic no-skill reference.
- **Balanced logistic regression:** transparent linear benchmark, with predeclared `C = 0.1` and `1.0`.
- **Random forest:** nonlinear tree ensemble with `n_estimators=50`, `max_depth=12`, class balancing and predeclared `min_samples_leaf = 2` and `8`.

### 6.2 Training and time-aware model selection

A **two-fold expanding-window** `TimeSeriesSplit` on the original training segment evaluates four predeclared configurations. The highest mean CV AP is selected within each family. Those winning family configurations are fitted on the full train segment and compared on the designated validation segment by AP. The final model is selected using validation AP. After selecting the family, a threshold grid is evaluated on validation **F2** and its best operating threshold is frozen; report its review volume, precision and recall. The test labels do not participate in the training or selection phases.

| Configuration | Family | Mean temporal CV AP | CV AP SD |
|---|---|---:|---:|
| RF_leaf2 | RandomForest | 0.790757 | 0.026807 |
| RF_leaf8 | RandomForest | 0.787969 | 0.022534 |
| LogReg_C0.1 | LogisticRegression | 0.768992 | 0.080458 |
| LogReg_C1.0 | LogisticRegression | 0.760875 | 0.079359 |

| Selected per-family config | Validation AP | Validation ROC-AUC |
|---|---:|---:|
| LogReg_C0.1 | 0.755406 | 0.969202 |
| RF_leaf2 | 0.754235 | 0.917433 |

Sources: [temporal CV](../artifacts/metrics/temporal_cv_summary.csv) and [validation](../artifacts/metrics/validation_models.csv).

**Figure 2. Validation model comparison and F2 threshold selection**

![Validation model comparison and F2 threshold selection](../artifacts/figures/model_selection.png)

The forest leads CV AP, while logistic C0.1 wins validation AP by a small observed difference. No significance or universal-superiority claim follows.

Selected **LogReg_C0.1**, validation AP **0.755406**, with exact frozen threshold **0.9998121282467486** (approximately 0.999812). Test AP **0.746075**, precision **75.7143%**, recall **70.6667%**, false positives **17**, false negatives **22**. Use the exact saved threshold for inference; display rounding is not a policy change. Both CV folds group identical timestamps, have strict train-before-evaluation order and both classes. There is zero embargo; fraud-label availability timestamps are unknown.

## 7. SEMMA Phase 5 — Assess

### 7.1 Frozen chronological holdout test

The following values come from the [canonical V3 summary](../artifacts/metrics/summary.json) and were independently recomputed from saved per-row scores. The baseline assigns the training fraud prevalence and predicts no fraud at threshold 0.5; its probability is not identically zero.

| Metric | Selected model | Prior-only baseline |
|---|---:|---:|
| Accuracy | 0.999315 | 0.998683 |
| Precision | 0.757143 | 0.000000 |
| Recall | 0.706667 | 0.000000 |
| F1-score | 0.731034 | 0.000000 |
| F2-score | 0.716216 | 0.000000 |
| ROC-AUC | 0.981808 | 0.500000 |
| Average precision | 0.746075 | 0.001317 |
| Brier score | 0.024062 | 0.001316 |
| Total flags / flagged fraction | 70 / 0.1229% | 0 / 0.0000% |

**Figure 3. Corrected-protocol test confusion matrix, ROC and PR curves**

![Corrected-protocol test confusion matrix, ROC and PR curves](../artifacts/figures/test_diagnostics.png)

Confusion counts: **TN 56,870; FP 17; FN 22; TP 53**. The threshold flags 70 of 56,962 test rows (0.1229%). High overall accuracy also arises for the baseline because prevalence is tiny; AP and queue metrics better describe the rare-label ranking task. False-positive cost and missed-fraud loss were not measured.

### 7.2 Capacity-constrained review and lift

| Review fraction | Reviewed | Fraud found | Precision | Recall | Lift |
|---|---:|---:|---:|---:|---:|
| 0.5% | 285 | 64 | 22.4561% | 85.3333% | 170.55 |
| 1.0% | 570 | 65 | 11.4035% | 86.6667% | 86.61 |

The 0.5% queue finds 64 fraud labels in 285 reviews; increasing to 1% adds only one fraud label for 285 additional reviews. This is observed label concentration, not a measured amount recovered or causal benefit. Boundaries have one equal score each; stable chronological row-order tie handling is explicit in [tie audit](../artifacts/metrics/capacity_tie_audit.csv).

### 7.3 Calibration, uncertainty and error costs

**Figure 4. Test calibration of the fixed class-weighted logistic scores**

![Test calibration of the fixed class-weighted logistic scores](../artifacts/figures/test_calibration.png)

**Probability quality fails the prior-baseline comparison:** Brier **0.024062** versus **0.001316** (lower is better). The highest score decile has mean score 0.4259 but observed fraud 0.01229 over 5,697 transactions. Class-weighted scores overstate absolute fraud risk in these bins; no test recalibration was performed. The extreme validation-selected threshold is not evidence of calibrated 99.98% fraud probability. See [calibration bins](../artifacts/metrics/test_calibration_bins.csv).

**Uncertainty:** `artifacts/metrics/uncertainty.json` contains exact binomial 95% confidence intervals for the observed threshold precision and recall, **conditional on independent transactions**. Source observations may be dependent, so these intervals may be too narrow. No valid bank-wide financial benefit can be derived without independent examples and outcome costs.

**Technical target assessment:** both original targets are met: AP 0.746075 >= 0.10; recall@top0.5% 0.853333 >= 0.40. Business release and probability calibration are not approved. Targets were not changed after viewing test results.

## 8. Reproducibility and pipeline outputs

Artifacts: `artifacts/models/fraud_bundle.joblib` packages the selected pipeline and validation-frozen threshold. Reloading the model must reproduce probabilities for sample test rows. `scripts/predict_batch.py` scores CSV files that **already contain** the anonymized `V1`–`V28` and `Amount` columns. The original PCA preprocessing is not published; this interface cannot consume raw real-world credit-card payments.

Notebook execution details: Python, pandas, matplotlib and sklearn versions from the actual local runtime; Colab execution is not certified, random seed 42, source URL and SHA-256, chronological split counts, model-family and threshold selection, and successful notebook cells. The local synthetic smoke test checks engineering correctness **only**, and is not empirical fraud evidence.

## 9. Discussion: business and methodological tradeoffs

The threshold emphasizes a selective alert policy (70 flags, 53 fraud labels), whereas fixed-capacity ranking finds more fraud at lower precision. Probability overstatement, rare-label uncertainty and late-window errors limit usability. Human-review capacity, blocking costs and fraud savings remain unmeasured.

## 10. Limitations

The historical sample is limited to two days in September 2013. Repeated cardholder transactions cannot be identified and kept together. The anonymized PCA dimensions cannot be interpreted as named customer/payment attributes and their original transformation cannot be reconstructed. This prevents direct product integration. Extremely few fraud examples make metrics unstable, and fraud prevalence can change with time. Training is balanced through class weights, not by changing the data distribution, but calibration may still be biased. A single selected chronological test segment measures one window, not new institutions or years. Exact row duplication does not prove transaction duplication. Labels are observational and may reflect review policies; decisions do not establish causal benefits. Fairness cannot be tested without protected-attribute access. Post-test revisions would require new independently held-out data.

## 11. Evidence-based recommendations

1. Evaluate a capacity-based human-review queue before considering automated transaction blocking.
2. Measure analyst time, false-positive friction, fraud amount recovered, and eventual label quality before designing a cost-sensitive threshold.
3. Request raw feature engineering documentation and new, governed historical data with timestamps and anonymized grouping keys for honest temporal and group-based testing.
4. Investigate calibration on future validation data and avoid interpreting class-weighted classifier scores as settled fraud probabilities.
5. Monitor prevalence, AP, recall@capacity, flag volumes, and false-positive burden; document retraining triggers and audit trails.
6. Run an approved controlled pilot to determine whether targeting improves outcomes compared with existing business rules.

## 12. Conclusion

The five SEMMA phases are implemented and reviewed with preserved source states and actual real-data outputs. Selected **LogReg_C0.1**, validation AP **0.755406**, with exact frozen threshold **0.9998121282467486** (approximately 0.999812). Test AP **0.746075**, precision **75.7143%**, recall **70.6667%**, false positives **17**, false negatives **22**. Use the exact saved threshold for inference; display rounding is not a policy change. The 0.5% queue reaches 85.33% recall, supporting further ranking investigation. This is educational replay, not calibrated bank-risk scoring or proven fraud prevention.

## 13. References

- ULB Machine Learning Group. [Credit Card Fraud Detection dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud). Kaggle.
- TensorFlow. [Classification on imbalanced data](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data). Public dataset mirror and methodological example.
- SAS. [Data Mining and SEMMA](https://support.sas.com/documentation/cdl/en/emcs/66392/HTML/default/n0pejm83csbja4n1xueveo2uoujy.htm).
- scikit-learn. [Average precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html), [TimeSeriesSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.TimeSeriesSplit.html), [Pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html).


## 13. Review history, uncertainty and evidence boundaries

The [final five-phase review](../reviews/SEMMA_Final_Review_Summary.md) links all ten critiques, full phase prompts/responses, V2/V3 changes and source archives. The reviewer is Codex, a GPT-6-based agent whose exact backend ID is not exposed; the two sequential rounds are not independent Claude/GPT-5 sessions. [External handoff](../reviews/EXTERNAL_REVIEW_HANDOFF.md) explains genuine course-required external feedback. Manual student checks and Colab execution are not signed off. Video work remains deferred.

The original uploaded V1 archive used row-count partitions 170,884/56,961/56,962 and shared Time=120396 across train/validation. Revised partitions are 170,888/56,957/56,962, with identical final time window. The timestamp correction was specified before inspecting uploaded test scores; all subsequent evaluation is nevertheless exposed-window replay. Historical V1 AP 0.746083 and corrected V3 AP 0.746075 must not be mixed. Original metrics/models are preserved under `reports/generated_artifacts/`; canonical `artifacts/` contains the corrected study.

The source PCA transformation is unavailable and may have been constructed outside the project's training boundary. Strict local preprocessing does not repair that unknown. Label availability and card-level grouping are also missing. Label-blind feature-hash overlap includes 312 signatures between training/test and 872 between validation/test; these are ambiguous repeated anonymized vectors, not proven duplicated events. No rows were removed based on exposed labels.

Conditional exact 95% intervals are precision 0.6399 to 0.8517 and recall 0.5902 to 0.8062. A 500-draw fixed-score IID bootstrap gives AP 0.6265 to 0.8517 and recall@0.5% 0.7704 to 0.9221. These assume transaction independence and omit retraining/selection variability, source dependence and future drift. [Time-block errors](../artifacts/metrics/test_time_block_errors.csv) show 5/11 fraud labels detected in the last row-quarter (recall 0.4545), versus 17/23, 21/30 and 10/11 earlier. These descriptive row-quarters can share boundary timestamps and are not separate forecasting experiments or tuning data.

The final local sklearn 1.8.0 bundle and CLI were checked against every saved test probability and real sample inference. The uploaded sklearn 1.6.1 model fails under 1.8.0, then passes unchanged under an isolated matching runtime; all historical metrics and capacity results match. Version metadata is recorded rather than patching serialized internals. Only trusted joblib files should be loaded. The original PCA mapping prevents use with raw real payments.

All fifteen notebook code cells executed; thirty-one tests passed. Full invalid-input, fold-isolation, schema and notebook/source parity evidence is separate from human verification. [REPORT_VALIDATION.md](REPORT_VALIDATION.md) maps sources and remaining steps. New processor data with event/card keys, label-maturity timing, suitable future calibration/evaluation and an approved cost-aware human-review pilot are required before operational claims.
