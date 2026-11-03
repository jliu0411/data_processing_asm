# Predicting Customer Churn with Machine Learning: An End-to-End CRISP-DM Case Study

*What a model that detects most churn labels can teach us about evaluation, outreach capacity and responsible deployment.*

## Introduction: a useful score still needs a decision

A retention team has a practical problem: it cannot contact every customer. A churn model could help decide which accounts deserve attention first. But a model that identifies customers who leave does not automatically identify customers who would stay if contacted.

That distinction shaped this project. Using the public IBM Telco Customer Churn sample, the study built a scoring workflow around CRISP-DM, from the initial business question through a local deployment prototype.

The selected logistic regression model detected **349 of 374 churn labels** in the test partition. It also flagged **456 customers whose labels were nonchurn**. Both numbers belong in the story. High recall can be valuable, but the review workload matters just as much when a team must act on the output.

## Following the six phases: start with Business Understanding

CRISP-DM provides a sequence of questions: What decision matters? What data is available? How should it be prepared? Which models should be compared? What does the evaluation support? How will scoring work? Its iterative structure keeps findings connected to the original purpose. The framework follows [IBM's CRISP-DM overview](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=dm-crisp-help-overview).

For Phase 1, the business objective was a prioritized queue for human review. The measurable modeling task was classification and ranking of observed churn labels. The original technical targets were average precision above the baseline and ROC-AUC above 0.70.

A hypothetical review capacity of 10% was kept separate from a classification threshold designed to emphasize recall. No actual staffing capacity, intervention benefit, contact cost or retained customer margin was available. The project therefore makes no numerical profit claim. A retention experiment would have to supply the missing business evidence.

## Understanding the dataset: Phase 2

The verified input contains **7,043 customers and 21 source columns**. There are **1,869 churn labels, or 26.54%**, and **5,174 nonchurn labels**. The predictors describe tenure, charges, contracts, payment methods, phone/internet subscriptions and recorded demographic or household attributes.

The source is an [IBM educational sample](https://github.com/IBM/telco-customer-churn-on-icp4d), also [available on Kaggle](https://www.kaggle.com/datasets/blastchar/telco-customer-churn). The acquired CSV matches the project's expected file checksum. That establishes which file was analyzed; it does not establish whether the sample represents a current provider's customers.

The audit found no duplicated customer IDs or duplicated full records. One subtle issue was `TotalCharges`: it arrived as text, and numeric conversion exposed **11 missing values**, all at zero tenure. A raw null count alone would have missed those blanks. The cleaning rule sets a missing accumulated total to zero only for a zero-tenure account.

### What the exploratory charts show

**Figure 1. Churn labels and account characteristics in the sample**

![Class counts, tenure distributions, monthly charges and contract-level churn rates](../artifacts/figures/eda_overview.png)

Churn-labeled customers are more concentrated at short tenures, and their monthly-charge distribution has a higher median. Month-to-month contracts show the highest observed contract-level churn rate.

The saved segment table gives a sharper example: **54.61%** observed churn among month-to-month fiber-optic customers, compared with **7.23%** among two-year fiber-optic customers. These groups contain 2,128 and 429 customers respectively. Their circumstances differ, so the contrast is not evidence that changing a contract would prevent churn.

Tenure and accumulated charges also overlap strongly: their Spearman rank correlation is **0.8892**. A model can learn useful patterns from correlated fields, but assigning the story to a single variable becomes difficult. These observations come from the [actual data-audit artifacts](../artifacts/metrics/data_quality_summary.json) and [segment rates](../artifacts/metrics/segment_rates.csv).

## Preparing the data: Phase 3

Customer IDs and the churn label were excluded from predictors. A new `ActiveServiceCount` feature counted positive subscriptions across six add-on services. It is a deterministic summary, so it does not need to learn anything from the outcome labels.

The stratified split used **4,225 training customers, 1,409 validation customers and 1,409 test customers**. Training data supported model fitting and cross-validation; validation supported candidate and threshold selection; the test partition evaluated the frozen choices.

Numeric imputation and scaling, plus categorical imputation and one-hot encoding, stayed inside sklearn pipelines. Each cross-validation training fold learned its own preprocessing values. A validation customer could not change the median or scaling used to fit that fold.

There is an important limit to the design: the original exploratory charts used the full dataset before partitioning, and test results were visible before later reviews. Test rows were excluded from fitting and selection, but strict holdout independence cannot be claimed. Later runs reproduced the frozen design; they did not create fresh independent evidence or search for a better test split.

## Building the models: Phase 4

The experiment compared a training-prior baseline, balanced logistic regression and balanced random forest. The baseline assigns every customer the training churn prevalence and predicts the majority class at threshold 0.5. It is useful precisely because a model should earn its complexity relative to a simple reference.

Logistic regression tested regularization strengths C = 0.1, 1.0 and 10.0. Random forest used 80 trees and a small search over maximum depth and minimum leaf size. Stratified three-fold cross-validation selected each candidate's hyperparameters using average precision. No additional model family was presented as a completed experiment.

**Figure 2. The cross-validation leader was not the validation winner**

![Average precision comparison across training-only CV and validation](../artifacts/figures/validation_model_comparison.png)

Random forest led mean CV average precision: **0.6709**, versus **0.6627** for logistic regression. On validation, logistic regression led: **0.6426**, versus **0.6331**. The declared validation rule therefore selected logistic regression. This is an observed ranking, not a claim that the small difference proves universal superiority.

A separate validation search selected threshold **0.300** by maximizing F2, which emphasizes recall. This operating point intentionally accepts more alerts to miss fewer churn labels. It does not automatically match a team's contact budget. The [model-comparison CSVs](../artifacts/metrics/validation_model_comparison.csv) retain the numerical evidence; their threshold-dependent comparison metrics use 0.5 before this separate search.

## Evaluating the results: Phase 5

The selected model's test results are shown alongside the baseline below. Full precision and the complete provenance remain in the [V3 results summary](../artifacts/metrics/summary.json).

| Test metric | Logistic regression, threshold 0.300 | Baseline, threshold 0.5 |
|---|---:|---:|
| Accuracy | 0.6586 | 0.7346 |
| Precision | 0.4335 | 0.0000 |
| Recall | 0.9332 | 0.0000 |
| F1 | 0.5920 | 0.0000 |
| F2 | 0.7584 | 0.0000 |
| ROC-AUC | 0.8427 | 0.5000 |
| Average precision | 0.6334 | 0.2654 |
| Brier score | 0.1677 | 0.1950 |

**Precision** asks how many flagged customers carry churn labels. **Recall** asks how many churn labels the model finds. **F1** balances those two; **F2** gives recall greater emphasis.

**ROC-AUC** describes how well scores order positive and negative examples across thresholds. **Average precision** summarizes the precision-recall trade-off as the score cutoff changes, making minority-label performance more visible. It is not the share of correct alerts at the chosen threshold, and it is not interchangeable with a trapezoidal PR-curve area. These definitions follow [sklearn's metric documentation](https://scikit-learn.org/1.8/modules/model_evaluation.html).

The baseline achieved higher accuracy because most customers had nonchurn labels. It found no churners at its classification threshold. Logistic regression instead achieved **93.32% recall and 43.35% precision**: useful recovery of positive labels, with a substantial false-alert burden.

**Figure 3. Test confusion matrix and ranking curves**

![Frozen-threshold confusion matrix, ROC curve and precision-recall curve](../artifacts/figures/test_model_diagnostics.png)

The four counts are **579 true negatives, 456 false positives, 25 false negatives and 349 true positives**. The model flags **805 of 1,409 customers**, or **57.13%**. A team could not treat this as a manageable queue without checking capacity. The technical AP and ROC-AUC targets were met; actual retention success remains unmeasured.

### Ranking is not the same as calibrated probability

**Figure 4. Scores tend to exceed observed churn rates**

![Test calibration curve against the ideal diagonal](../artifacts/figures/test_calibration.png)

The Brier score improves on the baseline, but the calibration curve remains below the diagonal. In the highest score bin, mean predicted score is **0.8627**, while observed churn is **0.7386**. Each of those averages describes the same 176 customers. Scores can rank accounts usefully while overstating absolute probability.

No recalibration was fitted on the exposed test data. Before using probabilities in financial calculations, a future study would need separate suitable calibration and evaluation data.

Uncertainty also matters. A fixed-model bootstrap using 500 resamples produced a conditional 95% interval of **0.5812 to 0.6856** for AP and **0.9053 to 0.9556** for recall. These intervals reflect resampling the observed labels and scores. They do not include model-training instability, earlier selection, future population changes or intervention effects.

## What we learned beyond the headline score

**Figure 5. Predictors the selected model relies on**

![Validation permutation importance ranked by average-precision decrease](../artifacts/figures/permutation_importance.png)

Tenure, internet service and contract led validation permutation importance. The calculation shuffles one predictor at a time and measures how much average precision falls. It indicates model dependence, not which variable causes churn or which intervention would change behavior. Correlated fields can share predictive information.

Subgroup errors make the same point about aggregate scores. Among test customers with two-year contracts, there were **nine churn labels and zero true positives**. The model's high overall recall concealed those misses. The small number of positive labels also makes that group's recall uncertain.

Recorded female/male groups had similar recall but different precision. Neither result certifies fairness. A real deployment would need a broader review, clear error tolerances, lawful data use and monitoring after outcomes mature.

The evidence also has a population boundary. This is a static educational sample without a verified observation period or longitudinal customer history. It cannot establish performance for a current provider or a defined future churn horizon.

## Turning predictions into action: Phase 6

A more selective policy is to review the highest-risk tenth. The **top 141 test scores contained 106 churn labels**, giving **75.18% precision and 2.832-fold lift** relative to test prevalence. That is concentration of existing labels. It is not a measured increase in customers retained.

Operationally, ranking could support a human-reviewed pilot with a contact budget agreed in advance. A randomized treatment/control campaign would then test whether the intervention improves retention and whether the benefit covers its costs. Contacting every high-risk customer without that evidence could spend money on ineffective offers.

The notebook saves the fitted preprocessing/classifier pipeline, threshold, schema and metadata. A local CLI and Streamlit prototype validate CSV predictors and return scores plus review flags without identifiers. Missing/unknown-category fractions can be inspected, and invalid numeric inputs are rejected.

Persistence testing uncovered a practical issue: the original saved model uses sklearn **1.6.1** and fails under **1.8.0**. It was successfully validated unchanged in a matching runtime. A compatible regenerated V3 bundle is available separately. Saving a file is therefore only part of reproducibility; the loading environment also matters.

Recorded V2 and V3 notebook executions completed all 17 code cells on real data, and the final automated test record contains **19 passes**. Streamlit AppTest verified initial rendering and actual compatible-model loading. This is a local demonstration, not a public service. Colab execution, full browser upload interaction and student manual inspection remain separate checks.

Monitoring references cover training categories, missingness, scores and flag rates. Future operators would also need mature-label error tracking, subgroup review, agreed drift thresholds, named owners and a rollback process. Retraining should follow a predeclared temporal evaluation rather than an automatic reaction to any distribution change.

## Conclusion

The result is a model that ranks churn labels usefully and a workflow that makes its limits visible. Logistic regression met the technical ranking targets, but high recall came with many false positives, imperfect calibration and uneven subgroup errors.

CRISP-DM helped connect those findings to the original decision. A defensible next step is a governed, capacity-limited pilot supported by temporal data and a randomized intervention study. The project demonstrates label prioritization and local scoring; it does not yet demonstrate customers saved or financial return.

*Evidence and disclosure: [the technical report](CRISP_DM_Report.md) and [validation record](REPORT_VALIDATION.md) link the actual artifacts. Codex assisted with implementation, writing and two sequential review rounds per phase. These were same-session AI reviews, not independent external reviewers or a substitute for the student's required verification.*

**Project repository:** [data_processing_asm](https://github.com/jliu0411/data_processing_asm). The repository URL is verified; publication of the final local files remains a manual step.
