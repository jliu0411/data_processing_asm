# Knowledge Discovery in Databases (KDD): Grocery Market Basket Analysis

**Status:** completed against the real Kaggle CSV and executed V3 local outputs. The original uploaded test outcomes were exposed before revisions; all replays preserve the original protocol rather than constitute independent confirmations. Student manual, Colab and exact external-model requirements remain separate.
**Dataset:** Heeral Dedhia, *Groceries dataset* (Kaggle): https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset  
**Notebook:** `../notebooks/01_KDD_Groceries_Market_Basket.ipynb`  
**Results record:** [canonical V3 summary](../artifacts/metrics/summary.json); [validation/source map](REPORT_VALIDATION.md). Original uploaded evidence remains under `reports/generated_artifacts/`.

## 1. Executive summary

This project applies the five-stage KDD framework to grocery purchase records to discover item co-occurrence and directional association rules. The business question is whether product combinations provide useful hypotheses for merchandising, and whether they improve a limited **offline basket-completion** task compared with recommending popular products. A basket is approximated by all product records for the same `Member_number` on the same `Date`. This is an assumption, not a verified receipt ID.

We use Apriori, minimum frequency counts, support, confidence, lift and leverage. Whole-date chronological partitions exclude the final period from threshold/rule fitting; the review discloses prior test exposure. A fixed offline test hides a randomly chosen item from each multi-item basket and asks whether it appears among the top three suggested complements.

**Verified result:** 38,765 purchase lines become 38,006 distinct member-date-item presences and **14,963 proxy baskets**, covering 3,898 members and 167 products. Training/validation/test contain **9,399/2,771/2,793 baskets**. Frozen support **0.003**, confidence **0.10**, lift **1.01**, minimum joint count **10**, maximum itemset size **3** produce **165 itemsets and 3 rules**. On 2,757 eligible test baskets, popularity and hybrid each hit **510 (18.4984%)**; rules-only hits **9 (0.3264%)** with **9.1404% coverage**. There is **no demonstrated hybrid improvement**.

The project yields *hypotheses*, not proof that recommending or bundling goods would increase purchases or revenue.

## 2. Introduction and business objective

Market basket analysis identifies products that appear together in transactions. For grocery retailers, these relationships may inform candidate bundles, shelf-placement experiments, or contextual product prompts. A frequent pair does not automatically imply strong association: popular items co-occur frequently by chance. We therefore report support, confidence and **lift relative to the consequent's base rate**.

**Business objective:** identify defensible, sufficiently supported product associations that can be reviewed by a merchandiser. **Data mining objective:** mine frequent product itemsets and generate directional rules. **Evaluation objective:** measure frozen offline hit@3 and rule coverage on later-date baskets, versus a popularity-only baseline. No available ground-truth purchase sequence or intervention data allow ROI or incremental conversion estimates.

## 3. Data source and scope

The actual Kaggle CSV contains exactly 38,765 purchase lines, 3,898 members and 167 distinct products. Source bytes acquired directly from the public Kaggle API match the uploaded SHA-256: `009a65ac0b8d8679b2a3fbc6c491aea307a42ad928f348c5add75e899c9c54fd`. [Source identity](../artifacts/metrics/source_identity.json) records method, fields and path; the raw dataset is Git-ignored.

A row represents **one product line**, not one transaction, and `Member_number` is a shopper identifier—not a receipt. Distinct same-day shopping trips by a shopper would be joined into the same proxy basket. The dataset has no quantities, prices, inventory, promotion exposures, or timestamps within each date. This limits the business conclusions.

### Provenance and reproducibility

The notebook retrieves `heeraldedhia/groceries-dataset` through `kagglehub` or accepts a local copy; a public gist fallback is documented in the notebook. Every run writes source provenance and SHA256 in the metrics folder. Fix random seed to 42 and record the train/validation/test date boundaries.

## 4. KDD Stage 1 — Selection

Select the fields needed for associations: member, calendar date and item description. Define the unit of analysis **before** mining: a de-duplicated product presence in a member-date basket. Do not group by member alone, which would conflate purchases made across unrelated visits. Distinguish the goal (conditional association) from product ranking and causal effectiveness.

**Evaluation criteria specified in advance:** held-out offline hit@3, fraction of eligible baskets covered by rules, meaningful support counts, comparison with popularity-only recommendations, and rule consistency in a later period.

## 5. KDD Stage 2 — Preprocessing

The pipeline checks missing values, parses day-first dates explicitly, removes records with invalid dates/IDs/items and normalizes product labels. It audits identical member-date-item lines, which may indicate multiple units, and collapses them **only because the research uses binary product presence**. No quantity claim is made.

The real audit finds **zero nulls or invalid excluded rows**, **759 repeated member-date-item lines** collapsed for binary presence, and **38,006 retained presence rows**. Raw = invalid exclusions + collapsed repeats + retained rows is asserted. Every collapsed source row maps to its retained representative in [lineage](../artifacts/metrics/presence_collapse_lineage.csv). Exclusion reasons/positions and normalization variants are recorded; the real normalization collision map is empty. No fuzzy product merging is performed. Edge tests cover blank IDs/items, nulls, impossible dates, leading-zero IDs and distinct product labels.

## 6. KDD Stage 3 — Transformation

Baskets are reconstructed with groupby `(Member_number, Date)`, yielding a sorted unique set of item labels and `basket_size`. For Apriori, transaction sets are conceptually binary item-presence vectors. The project uses transaction-ID intersections for efficient frequency counting, so the full dense one-hot matrix need not be materialized.

Sort unique transaction dates; assign the earliest 60% of dates to training, the next 20% to validation and the final 20% to testing. **No date overlaps partitions**, although the same customer may legitimately occur in multiple periods. This temporal split is more defensible for later-period generalization than randomizing identical-day baskets, but it cannot remove all operational selection biases.

| Period | Baskets | Distinct dates | Date range | Single-item baskets | Eligible multi-item baskets | Mean size |
|---|---:|---:|---|---:|---:|---:|
| train | 9,399 | 436 | 2014-01-01 to 2015-03-13 | 138 | 9,261 | 2.3439 |
| validation | 2,771 | 145 | 2015-03-14 to 2015-08-05 | 31 | 2,740 | 2.8907 |
| test | 2,793 | 147 | 2015-08-06 to 2015-12-30 | 36 | 2,757 | 2.8521 |

Whole-date allocation is 436/145/147 distinct dates, not exact basket fractions. Training has 138 singleton baskets (1.4682%); the last period excludes 36 singletons from its 2,757-case completion task. Canonical row order is lexical member then date, preserved for deterministic masking rather than claimed to be a purchase sequence. Recurring members number 1,783 train/validation, 1,811 train/test and 996 validation/test; identities are not scoring inputs. Source: [period audit](../artifacts/metrics/period_basket_statistics.csv), [transformation audit](../artifacts/metrics/transformation_audit.json).

![Training item frequencies and basket-size distribution](../artifacts/figures/training_items_and_basket_sizes.png)

*Figure 1. Training-only popularity and basket sizes.* Whole milk occurs in 1,270/9,399 training baskets (13.5121%), other vegetables in 1,017 (10.8203%) and rolls/buns in 975 (10.3734%). Mean training basket size is 2.3439, median 2. Small baskets restrict antecedent context; singleton ineligibility is quantified rather than assumed to dominate.

![Training co-occurrence counts](../artifacts/figures/train_cooccurrence.png)

*Figure 2. Co-occurrence among common training products. Raw joint counts are not adjusted for popularity and must not be interpreted as lift.*

## 7. KDD Stage 4 — Data Mining

### 7.1 Apriori candidate discovery

Use an Apriori implementation based on vertical transaction-ID sets. Its anti-monotonicity principle prunes any size-*k* candidate when a size-*k−1* subset is infrequent. Search itemsets containing up to three items. Candidate minimum support values are 0.0015, 0.003 and 0.005 of **training baskets only**. The number of required baskets is automatically computed from the training-set size; support is **not** based on raw purchase-line rows.

### 7.2 Directional association rules

For rule `A → B`:

- Support = number of baskets containing `A ∪ B` / number of baskets.
- Confidence = number containing `A ∪ B` / number containing `A`.
- Lift = confidence / support(`B`). Lift above one indicates positive association relative to the base rate, not causal impact.
- Leverage = support(`A ∪ B`) − support(`A`) × support(`B`).

The notebook requires a joint count of at least 10, minimum lift 1.01, confidence in {0.05, 0.10, 0.15}, and a **single-item consequent**. Multiple-antecedent rules are allowed for itemsets of size three. Model-selection and threshold tuning use validation only. Differences in thresholds should be analyzed together with rule count, coverage and validation hit@3; avoid choosing rules for spectacular lift on tiny counts.

![Validation parameter comparison](../artifacts/figures/validation_thresholds.png)

*Figure 3. Validation performance for tested mining thresholds; overlapping support values may contain several confidence settings.*

![Association-rule strength](../artifacts/figures/rule_strength.png)

*Figure 4. Selected training rules ranked by lift and shown by support/confidence.* The rules have only 39, 57 and 41 joint baskets; lift ranges from 1.0401 to 1.0961. All are exploratory, and their later-period lift fails to remain above 1.

### 7.3 Actual selected rules and offline application

| Rule | Antecedent baskets | Joint count | Support | Confidence | Lift | Leverage |
|---|---:|---:|---:|---:|---:|---:|
| fruit/vegetable juice -> rolls/buns | 343 | 39 | 0.004149 | 0.113703 | 1.096093 | 0.00036377 |
| bottled beer -> whole milk | 388 | 57 | 0.006064 | 0.146907 | 1.087229 | 0.00048656 |
| pip fruit -> rolls/buns | 380 | 41 | 0.004362 | 0.107895 | 1.040105 | 0.00016820 |

Counts/support use **9,399 training baskets**, not 38,765 raw lines. Support 0.003 implies at least 29 training baskets, so minimum joint 10 is not an additional stronger gate in this selected configuration. Fruit/vegetable juice -> rolls/buns has confidence 39/343=11.3703%, versus rolls/buns base support 975/9399=10.3734%; its lift 1.0961 is modest. Bottled beer -> whole milk has 57 joint baskets, confidence 14.6907%, lift 1.0872. These are exploratory conditional associations, not causal cross-sell effects. Source: [rule table](../artifacts/metrics/association_rules.csv).


Score matching rules using a transparent combination of confidence, log-lift and square-root joint count. Recommend unseen consequents, de-duplicate candidates and optionally fill remaining slots from the training popularity list. Save the rules, training popularity prior and chosen thresholds as `../artifacts/models/kdd_rule_bundle.json`.

The test's hidden-item task is **within-basket completion**, not a next-basket forecast or a live recommendation experiment.

## 8. KDD Stage 5 — Interpretation and Evaluation

The original protocol freezes training rules and validation choices before evaluation. The uploaded final-period results were already visible during this review, so later runs are **fixed-protocol reproducibility/evidence checks on an exposed window**, not a fresh independent test. No grids, scoring formula, dates or masking seeds were changed in response. Each eligible test basket hides one item with seed 43; all methods use exactly the same observed/hidden pair.

| Policy | Hit count / eligible baskets | Hit@3 | Rule coverage |
|---|---:|---:|---:|
| Popularity top-3 baseline | 510 / 2757 | 18.498368% | 0.000000% |
| Apriori rules only | 9 / 2757 | 0.326442% | 9.140370% |
| Apriori rules + popularity fallback | 510 / 2757 | 18.498368% | 9.140370% |

[Per-case evidence](../artifacts/metrics/test_completion_cases.csv) independently reproduces all masks, recommendations, hits and coverage. Exactly 252 baskets permit a rule suggestion; rules-only finds 9 hidden items overall. **All 2,757 hybrid recommendation sets equal the popularity sets**, including every hit indicator. The three rule consequents are already top-popularity products; reordering them adds no hit@3 value here. This does not prove rules can never help elsewhere.

![Held-out policy comparison](../artifacts/figures/holdout_policy_comparison.png)

*Figure 5. Frozen final-period basket-completion hit@3 for three approaches. The figure does not measure revenue uplift.*

### 8.1 Stability across periods

Recompute selected-rule support/confidence/lift without altering the rules. Test counts below 10 are explicitly flagged; undefined confidence remains missing, not zero. Training and test base rates are retained, and [selected validation stability](../artifacts/metrics/selected_rule_validation_stability.csv) is descriptive rather than a new rule-filtering pass.

| Rule | Train joint | Test antecedents | Test joint | Train confidence | Test confidence | Train lift | Test lift | Low test joint (<10) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| fruit/vegetable juice -> rolls/buns | 39 | 78 | 6 | 0.113703 | 0.076923 | 1.096093 | 0.659037 | True |
| bottled beer -> whole milk | 57 | 151 | 22 | 0.146907 | 0.145695 | 1.087229 | 0.725360 | False |
| pip fruit -> rolls/buns | 41 | 181 | 11 | 0.107895 | 0.060773 | 1.040105 | 0.520676 | False |

![Temporal rule confidence](../artifacts/figures/temporal_rule_stability.png)

*Figure 6. Selected-rule confidence in training versus the later test period.* All three test lifts are below 1: 0.6590, 0.7254 and 0.5207. Bottled beer -> whole milk confidence is similar across periods, but lift falls because the consequent becomes more common. Stable confidence alone does not certify a stable positive association. Juice -> rolls/buns has only 6 test joint baskets and is flagged. No test-based rule replacement follows.

### 8.2 Interpretation and risk of mismeasurement

A hidden basket item is artificially withheld after the completed purchase; the approach does not establish that the product was purchased later, that a real user would accept a recommendation, or that any recommended item yields incremental margin. Baskets with one item are ineligible for this evaluation: their prevalence must be reported. Uploaded test results were exposed before revision; no further mining or ranking optimization follows these diagnostics.

## 9. Presenting discovered knowledge / prototype

The project exports human-readable CSVs of itemsets and rules, six figures, an artifact summary, and a JSON-based recommendation bundle. A local Streamlit interface presents candidate complements for a selected basket; an equivalent command-line script supports repeatable demonstration. Neither is a hosted, production-validated recommender. Include screenshots from a successful real-data run during final walkthrough preparation.

## 10. Main findings

The verified findings are:

1. **Popularity:** whole milk, other vegetables and rolls/buns lead training supports (13.5121%, 10.8203%, 10.3734%).
2. **Modest training associations:** three selected rules have 39, 57 and 41 joint baskets and lift only 1.0401-1.0961. None retains lift above 1 in the test period; do not describe them as robust positive cross-sell relationships.
3. **Coverage:** rules apply to 252/2757 eligible baskets (9.1404%); fallback supplies most recommendations.
4. **No improvement:** hybrid and popularity each score 510/2757 (18.4984%), with identical recommendation sets; rules-only scores 9/2757.
5. **Temporal caution:** all three positive training lifts reverse below 1 on the later baskets, and one rule has only 6 joint test observations.

If no rule has persuasive support, state that finding rather than forcing a recommendation.

## 11. Limitations and threats to validity

- **Basket identification:** same member+calendar date can pool separate shopping trips.
- **No quantities, prices or profit:** cannot infer purchase volume, cross-sell revenue, product margin, promotional impact or ROI.
- **No intra-basket order:** item withholding simulates a basket-completion proxy, not a real browsing or checkout sequence.
- **Short baskets / limited coverage:** some baskets produce no rule match; popularity fallback can dominate and conceal weak rules.
- **Selection and temporal drift:** dates cover limited retail contexts; assortments, customer preferences and promotions can change.
- **Association is not causation:** high lift does not prove one item induces purchase of another.
- **Multiple comparisons:** mining many rules increases false discoveries and interpretability hazards.
- **Holdout exposure:** uploaded final-period outcomes were visible before revisions. Fixed-protocol replays verify evidence, not new independent performance, and no further optimization follows these results.
- **Privacy and fairness:** customer identifiers should not be displayed in deployment and user-specific recommendations would require governance not represented in the public data.

## 12. Recommendations and future work

1. **Merchandising review:** prioritize high-count, directionally stable rules, not merely the highest-lift pairs.
2. **Controlled experiment:** randomly test candidate bundles, shelf placements or prompts and measure incremental conversion, margin and returns.
3. **Collect receipt IDs and timestamps:** reconstruct actual baskets and session order; collect quantities and prices if business use requires them.
4. **Monitor operational performance:** coverage, rule drift, calibration of business assumptions, popularity shifts, inventory, user experience and opt-outs.
5. **Evaluate stronger baselines:** compare against co-occurrence/popularity models and more realistic session-aware recommendation methods.
6. **Reassess generalizability:** validate on additional stores, regions and recent periods when available.

## 13. Conclusion and references

The five-stage KDD workflow is locally reproducible and its arithmetic, basket construction and prototypes are verified. The central empirical conclusion is negative: selected association rules add no hit@3 value over the simple popularity baseline in this masked-basket task. Prefer the simpler baseline for this evaluated proxy; use the rules only as exploratory merchandising hypotheses, with fresh receipt-level evidence and controlled retail tests before business claims.

**References**

1. Heeral Dedhia. [Groceries dataset, Kaggle](https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset).
2. Agrawal, R. and Srikant, R. (1994). [Fast Algorithms for Mining Association Rules](https://rsrikant.com/papers/vldb94.pdf), VLDB. Original author-hosted paper; local implementation is independently tested.
3. Fayyad, U., Piatetsky-Shapiro, G. and Smyth, P. (1996). [From Data Mining to Knowledge Discovery in Databases](https://fayyad.com/from-data-mining-to-knowledge-discovery-in-databases/), AI Magazine. KDD includes selection, preparation and interpretation beyond mining.
4. Project primary evidence: [readable implementation](../src/kdd_utils.py), [executed notebook](../notebooks/01_KDD_Groceries_Market_Basket.ipynb) and [independent artifact audit](../validation/review_runs/Phase_05_V3/artifact_validation.json).


## Appendix A. Numerical validation, uncertainty and review trace

All 165 selected itemset counts and supports were checked directly against training baskets. All three directional rules were independently checked for joint/antecedent counts, support, confidence, lift and leverage. Exhaustive fixtures test anti-monotonicity, maximum length, count boundaries and output determinism. A generic undocumented two-basket Apriori floor was replaced with an explicit min_count default 1; real training thresholds require at least 15 baskets, so selected real results remain unchanged. Cached rule evaluation reproduces every original validation-grid metric and reduces this host's full prefix from 43.83s to 6.241s. Mining resource exports use Python allocation peaks, not total process RSS.

A 500-draw fixed-mask member-cluster bootstrap over 1,971 represented test members gives a conditional 95% interval 0.1721 to 0.1991 for popularity/hybrid hit@3 and 0.00144 to 0.00545 for rules-only. The paired hybrid-minus-popularity interval is 0-0 because every hit/set matches in these fixed cases; it is not proof of population equivalence. Member exchangeability is assumed; shared calendar effects, new masks, threshold selection and future shifts are not captured. [Conditional evaluation](../artifacts/metrics/conditional_evaluation.json) and exact binomial per-rule intervals document these assumptions. Rule mining remains exploratory with no multiple-testing significance guarantee.

The JSON bundle was validated for vocabulary, single consequents, finite confidence/lift/support and integer counts; invalid k and malformed baskets are rejected. CLI inference works from another directory, unknown items safely produce no rules-only result, and popularity fallback is explicit. Automated Streamlit AppTest loaded the actual JSON and clicked a real suggestion. This is a local demo, not hosted deployment. Evaluation member/basket hashes are reproducibility keys, not a promise of anonymity.

Two sequential same-session Codex critique/revision rounds per stage are documented in [the final review](../reviews/KDD_Final_Review_Summary.md), with full prompts/responses, timestamps, source snapshots/diffs and actual tests. Codex is GPT-6-based; an exact backend ID is unavailable. These are not independent Claude/GPT-5 reviews or student manual verification. All 16 code cells executed locally on real data and 46 tests passed. Colab, human inspection, publication and specifically required external-model reviews remain separate. Video work is deferred.

[REPORT_VALIDATION.md](REPORT_VALIDATION.md) maps figures and results to canonical V3 files. Original uploaded metrics/graphs/JSON remain unchanged under reports/generated_artifacts. No synthetic metrics, new model-family claims, revenue uplift or commercial deployment were substituted for missing evidence.
