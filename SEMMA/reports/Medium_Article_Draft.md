# Finding Fraud in a Sea of Legitimate Payments: A SEMMA Machine Learning Case Study

*Updated from real-data corrected V3 outputs. This is a local, exposed-window study; no new independent test or production fraud prevention is claimed.*

Imagine examining hundreds of thousands of credit-card transactions in search of a tiny number of suspicious payments. Catching a bad payment matters, but so does not unnecessarily disturbing legitimate customers. That tension makes credit-card fraud detection a classic data-mining problem: the rare events you want to find are surrounded by ordinary activity.

This project approaches the challenge using **SEMMA: Sample, Explore, Modify, Model, and Assess**. Rather than chasing headline accuracy, I use time-aware evaluation and look at whether a limited investigation queue could find a useful share of known fraud cases.

## The data: rare events are the whole problem

The [ULB Credit Card Fraud Detection dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) contains **284,807** anonymized card transactions from September 2013. Only **492** are labeled fraudulent—about **0.17275%**. That means a model that simply says “not fraud” to everything gets the overwhelming majority of transactions right while failing the task that matters.

Its features include `Amount`, `Time` (seconds since the first observed transaction), and 28 anonymized PCA components called `V1` through `V28`. Those anonymous features help protect confidentiality, but they also limit what we can explain about the underlying behavior. I cannot translate an important `V` component into a human story like “late-night shopping” or “unusual location” without information the dataset does not provide.

## S — Sample: keep the rare cases and respect time

Sampling is often about making data manageable. Here, naïvely taking a tiny uniform sample could throw away most of the positive cases. Instead, I retain the available labeled records for modeling and use a separate **25,000-row random sample from the training period** for quick exploratory views.

I order transactions by their available `Time` value and keep the earliest approximately 60% for training, the next approximately 20% for model selection and threshold tuning, and the latest 20% for a final holdout test. This better resembles a model trained on earlier transactions and scored on later ones, although **two days of data are not enough to establish long-term stability**.

| Period | Rows | Fraud | Fraud rate | First Time | Last Time |
|---|---:|---:|---:|---:|---:|
| train | 170,888 | 360 | 0.210664% | 0 | 120396 |
| validation | 56,957 | 57 | 0.100075% | 120397 | 145247 |
| test | 56,962 | 75 | 0.131667% | 145248 | 172792 |

Identical timestamps stay together. The sampled training subset contains 62 fraud labels among 25,000 rows, while the full training segment contains 360. A sample can be useful without perfectly matching prevalence.

## E — Explore: the interesting part is what accuracy hides

The first chart looks at class counts, amounts, time-window fraud prevalence and anonymous PCA-feature associations.

**Figure 1. Training-only fraud balance, amounts and anonymous associations**

![Training-only fraud balance, amounts and anonymous associations](../artifacts/figures/explore_overview.png)

The log-scale class-count view is important because a normal linear bar chart makes the fraud class almost invisible. I also examine `log(1+Amount)` because payment sizes can be strongly skewed, but a high amount alone is neither fraud nor evidence of fraud. A temporal-rate chart helps identify whether the fraction of fraud changes across the short observed window. A few transformed features may correlate with the target, but correlation here does not reveal a cause.

The actual training data show a fraud Amount median of 11.385 versus 21.9 for genuine transactions, even though the fraud mean is higher. Skew matters. There are 640 repeated full rows and 5,263 repeated model-feature vectors when Time/Class are excluded. Those are different definitions; without event identifiers, neither proves a duplicate payment. No such rows were deleted. V17 has the largest absolute training target correlation (0.4129), but its underlying business meaning is unavailable.

## M — Modify: avoid leaking future information

I keep the anonymous PCA components and payment amount. I exclude raw `Time` from model input: it provides a source-relative clock whose values would be outside the training period during chronological testing.

Within an sklearn pipeline, numerical PCA inputs are imputed if needed and standardized. Payment amount receives a `log1p` transformation and training-fitted scaling. These operations are fitted separately inside each training fold, rather than learning from future or test examples.

Instead of synthesizing extra fraud records, I use class-weighted algorithms. This increases attention to rare positive labels but raises a separate concern: a model's numerical scores may not be accurately calibrated fraud probabilities.

## M — Model: compare a baseline with two different approaches

The baseline is deliberately simple: predict the fraud prevalence seen during training. Against that, I compare **balanced logistic regression** and a **class-weighted random forest**. Logistic regression is a useful linear reference; random forest can represent nonlinear patterns among the anonymous variables.

Four fixed configurations are compared using expanding-window cross-validation within the training segment. The best configuration of each model family is then compared on validation data using **average precision (AP)**, which emphasizes whether fraud is concentrated near the top of a ranked list. A separate validation-only search selects the threshold that maximizes F2, favoring recall.

**Figure 2. Validation model selection and the frozen F2 threshold**

![Validation model selection and the frozen F2 threshold](../artifacts/figures/model_selection.png)

Random forest leaf2 leads temporal CV AP (0.790757), while logistic C0.1 wins validation AP (0.755406 versus 0.754235). The declared rule therefore selects **LogReg_C0.1**. Validation alone chooses threshold **0.9998121282467486** by F2; use that saved value for inference. The small validation difference is not proof of universal model superiority.

## A — Assess: what happens on later transactions?

The original later test period was excluded from fitting and selection. Its uploaded results were then visible during review. The corrected study keeps that final time window unchanged and replays the fixed protocol; it is not a fresh independent test. Timestamp integrity corrections were identified before those results were inspected. No test-directed model or threshold optimization followed.

| Metric | Selected model on chronological test | Baseline |
|---|---:|---:|
| Average precision | 0.746075 | 0.001317 |
| ROC-AUC | 0.981808 | 0.500000 |
| Precision | 0.757143 | 0.000000 |
| Recall | 0.706667 | 0.000000 |
| F1 / F2 | 0.731034 / 0.716216 | 0.000000 / 0.000000 |
| Alerts produced | 70 | 0 |

**Figure 3. Fixed-model test errors and ranking curves**

![Fixed-model test errors and ranking curves](../artifacts/figures/test_diagnostics.png)

Even a high recall may come with a large false-positive workload. For that reason I also simulate a much more operational question: **what if reviewers could investigate only the top 0.5% or 1% of transactions by score?** The notebook reports precision@k, recall@k, and lift compared with the natural fraud prevalence.

| Review fraction | Reviewed | Fraud found | Precision | Recall | Lift |
|---|---:|---:|---:|---:|---:|
| 0.5% | 285 | 64 | 22.4561% | 85.3333% | 170.55 |
| 1.0% | 570 | 65 | 11.4035% | 86.6667% | 86.61 |

At the top 0.5%, reviewers would examine 285 rows and find 64 of the 75 fraud labels. Doubling the queue finds only one additional fraud label in this test period. The threshold policy is different: 70 alerts contain 53 fraud labels, with 17 false alarms and 22 fraud misses. These simulations do not measure costs, customer friction or money recovered.

**Figure 4. Class-weighted scores versus observed fraud rates**

![Class-weighted scores versus observed fraud rates](../artifacts/figures/test_calibration.png)

Calibration matters because “0.8 risk” should not be interpreted as “80% chance of fraud” unless the model has actually demonstrated that correspondence. Class weighting can improve class detection at the expense of reliable probability estimates. I therefore inspect the observed fraud rate in model-score bins and report the Brier score; I do not use the final test set to recalibrate the model.

## Lessons, limitations, and next steps

The most important lesson is that fraud detection is as much about **prioritization and uncertainty** as classification. A model with a strong ranking can still be impractical if it sends too many legitimate transactions for review. The cost of an error also differs by transaction and customer, which this anonymized dataset cannot fully encode.

This experiment has boundaries worth stating clearly. It covers a short historical interval and lacks interpretable raw card data, account histories, complete identifiers, and the original PCA feature pipeline. The anonymized fields are sufficient for reproducing an academic experiment, not for deploying a real fraud system. The holdout test measures performance in one later slice of that same short period; future years, banks and fraud schemes may behave differently.

A logical next step would be to evaluate a capacity-limited human-review queue with genuine bank data, measure false-positive friction and analyst workload, validate on many separate future periods, check calibration and subgroup harms with appropriate governance, and only then run a controlled operational pilot.

## Conclusion

SEMMA connected the data, transformations, model comparison and evaluation in a traceable workflow. Logistic C0.1 achieves AP 0.746075, precision 75.71% and recall 70.67% at the frozen threshold; the top-0.5% ranking captures 85.33% of fraud labels. Those are useful ranking results with important calibration, dependence and exposed-test limitations. The deliverable is an educational replay, not production-ready fraud prevention.

*Evidence: [technical report](SEMMA_Report.md), [validation record](REPORT_VALIDATION.md), and [five-phase review](../reviews/SEMMA_Final_Review_Summary.md). Dataset: [ULB/Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud). Methodology: [SAS SEMMA](https://support.sas.com/documentation/cdl/en/emcs/66392/HTML/default/n0pejm83csbja4n1xueveo2uoujy.htm). Repository/article publication remains a student task; the video walkthrough is deferred.*


## What the two review rounds changed

Both rounds were performed sequentially for each phase by the same Codex agent. The records include full phase prompts, responses, actual model identity, timestamps, scores, source snapshots and execution evidence. They are not independent Claude/GPT-5 transcripts. If the course requires an external model, the [handoff instructions](../reviews/EXTERNAL_REVIEW_HANDOFF.md) explain how to obtain and cite genuine responses.

The revisions keep simultaneous timestamps in one partition and one CV side, strengthen schema/metric validation, check training-statistic isolation, save recomputable test scores, and expose uncertainty and calibration failures. Both full assessment versions completed all fifteen code cells locally on the real CSV; thirty-one automated tests passed. Colab and student manual checks remain separate.

The probability comparison is especially important: model Brier is **0.024062**, worse than the prior baseline's **0.001316**. In the highest score decile, mean score is 0.4259 while observed fraud is 0.01229. Strong ranking does not make these numbers calibrated fraud probabilities. No test recalibration was performed.

A 500-draw fixed-score IID bootstrap gives an AP interval of **0.6265 to 0.8517** and top-0.5% recall interval of **0.7704 to 0.9221**. Unknown card/entity dependence can invalidate the independence assumption, and these intervals omit model-development and future-drift uncertainty. In the final descriptive test row-quarter, only 5 of 11 fraud labels are detected, showing how aggregate recall can conceal a weaker short window.

The original uploaded model is preserved. It requires matching sklearn 1.6.1 rather than the local 1.8.0 runtime; in an isolated matching environment it reproduces all original test metrics. The corrected V3 bundle is separately validated with every test score, saved inference examples and CLI output. Neither bundle can reconstruct the unavailable PCA encoder from raw bank transactions.

The next defensible step is new governed processor data with label-availability and event/entity information, independent temporal evaluation, suitable calibration data and an approved cost-aware human-review pilot. There is no automated blocking recommendation or measured causal/financial benefit.
