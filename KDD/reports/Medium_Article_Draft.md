# What Grocery Shopping Baskets Can Teach Us: A Five-Stage KDD and Apriori Case Study

*An end-to-end Python project for discovering product associations—with careful validation and an important warning about what the findings cannot prove.*

*Unpublished manuscript based on verified real-data V3 outputs. The result: association rules did not improve the evaluated popularity baseline.*

---

Every trip to a grocery store produces a small record of decisions. A shopper might purchase milk and yogurt, bread and butter, or perhaps a combination that is less obvious. Over thousands of baskets, those choices can reveal regular patterns: products that appear together more frequently than we would expect from their popularity alone.

This is the idea behind **market basket analysis**, one of the classic applications of data mining. Retailers can use it to generate ideas for product bundles, cross-selling experiments and smarter shopping interfaces. The goal is not to guess why someone bought an item. The goal is to discover reliable co-occurrence relationships and then test whether those patterns are useful.

In this project, I applied the **Knowledge Discovery in Databases (KDD)** methodology to the public [Groceries dataset on Kaggle](https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset). The implementation uses Python and an Apriori-style frequent-itemset miner. It follows five stages: **Selection, Preprocessing, Transformation, Data Mining, and Interpretation/Evaluation**.

A key principle runs through the entire project: **association is not causation**. Even a strong rule does not prove that a product recommendation will create an additional sale.

## Stage 1: Selection — Choose the right unit of analysis

The dataset includes three basic fields: a customer/member number, a purchase date, and the name of a purchased product. It contains approximately 38,765 purchase-line records in the commonly shared public version, but the correct number in a research report should always come from the actual file used for analysis.

Here is the surprising part: one CSV row is **not** necessarily one shopping basket. It represents a product line attributed to a shopper on a particular date. A shopping basket may span several rows. Consequently, we need to define what counts as “together” before mining any patterns.

I grouped records by **member number and calendar date** and treated the distinct item names within each group as one basket. This reconstructs a workable transaction representation, but it comes with a limitation. If a customer made two visits on the same day, the dataset cannot distinguish them, and they would be grouped into a single proxy basket.

This matters because an incorrect transaction definition can make completely unrelated items appear to be purchased together.

The verified file contains **38,765 purchase lines**, **3,898 members** and **167 products**. After presence-only cleaning, it produces **14,963 member-date proxy baskets**. These numbers come from the actual Kaggle bytes, whose SHA-256 matches the original uploaded experiment.

## Stage 2: Preprocessing — Clean data without erasing meaning

Next I inspected missing values, parsed dates using the dataset's day-month-year format, normalized product labels, and checked repeated member-date-item records.

Repeated entries deserve special care. Two appearances of “whole milk” for the same customer and date might indicate that the shopper purchased more than one unit. Calling the second row an erroneous duplicate would be premature. For this particular analysis, however, I care about **whether an item is present in a basket**, not the number of units purchased. I therefore collapse repeated item names only after recording how many repeated rows were observed.

I also avoided removing infrequent products simply because they were rare. In association mining, unusual combinations can be interesting; the correct place to manage statistical instability is with explicit minimum support and count thresholds.

The actual audit found **zero invalid rows and zero missing values**, with **759 repeated member-date-item lines** collapsed into **38,006 distinct product presences**. Every collapsed source row maps to a retained representative; normalization produced no observed raw-label collision in this file. Dates range from **January 1, 2014 to December 30, 2015**. The cleaning policy preserves punctuation and distinct names rather than using fuzzy product matching.

## Stage 3: Transformation — Turn purchase lines into baskets

After cleaning, each reconstructed basket becomes a set of items. A simple example might look like this:

`{whole milk, yogurt, rolls/buns}`

This is equivalent to a binary transaction matrix: an item is either present or absent. I used a transaction-ID intersection approach in the Apriori implementation, which allows efficient support counting without first building a large dense matrix.

I also split the baskets **chronologically**. The earlier 60% of dates form the training period, the next 20% form the validation period, and the last 20% are reserved for final evaluation. The cutoffs are calculated using unique dates, which means a date never spans more than one partition. A customer may appear in more than one period, because their shopping behavior can continue over time.

The actual periods contain **9,399 training**, **2,771 validation** and **2,793 test baskets**, with boundaries March 13 and August 5, 2015. The test starts August 6. Its **36 one-item baskets** are ineligible for hiding one product while retaining context, leaving **2,757** test cases. Dates do not overlap; members can recur, with **1,811** represented in both training and test. This is later-period evaluation within the same population, not a test of unseen customers.

Why not simply shuffle the rows? Because rows from the same basket could end up in different partitions, and even a shuffle of complete baskets might hide how patterns change over time. A later-period test is a more realistic way to ask whether learned associations transfer beyond their original training window.

![Training item frequency and basket size](../artifacts/figures/training_items_and_basket_sizes.png)

*Figure 1. Training-only item frequency and basket size.* Whole milk appears in **1,270 of 9,399 training baskets (13.5121%)**, other vegetables in **1,017 (10.8203%)**, and rolls/buns in **975 (10.3734%)**. The average training basket contains **2.3439** distinct products; **138** training baskets contain only one item.

Looking at product popularity is useful, but it does not tell the whole story. A common product will appear alongside many other products simply because it is common.

![Training co-occurrence counts](../artifacts/figures/train_cooccurrence.png)

*Figure 2. Product co-occurrence in the training period. A large count is not necessarily a strong association.*

## Stage 4: Data Mining — Discover patterns with Apriori

The Apriori algorithm searches for **frequent itemsets**. It relies on a useful property: if a group of items is frequent, then every smaller subset of that group must also be frequent. This lets the algorithm prune combinations that cannot possibly reach the required support.

I searched for itemsets of up to three products and used the following measures to understand the directional rules:

- **Support:** the share of baskets containing all the items in a rule.
- **Confidence:** among baskets containing the rule's starting item(s), the share that also contain the suggested item.
- **Lift:** how much more frequently the suggested item occurs with the starting item(s) than its overall popularity would predict.
- **Leverage:** the excess joint frequency above the frequency expected under independence.

Consider the actual rule **bottled beer -> whole milk**. There are **388 training baskets containing bottled beer**, and **57 also contain whole milk**. Confidence is therefore **57/388 = 14.6907%**. Whole milk occurs in **13.5121%** of all training baskets, so lift is **1.0872**. This is a modest association above its base rate, not a dramatic cross-sell result or proof that beer causes milk purchases.


I also imposed minimum support and joint transaction-count requirements. A rule seen in just a handful of baskets can show impressive lift by coincidence. An interpretable and repeatable result is usually more useful than an extreme metric from tiny evidence.

Model parameters—including minimum support and confidence—were selected using the **validation period**, not the final test period.

![Discovered rule strength](../artifacts/figures/rule_strength.png)

*Figure 3. The three selected training rules and their support/confidence trade-offs.* Small lifts need the supporting counts and later-period checks; colorful points alone do not establish useful recommendations.

The fixed validation search selects **minimum support 0.003**, **confidence 0.10**, **lift 1.01**, **minimum joint count 10**, and maximum itemset size **3**. It yields **165 frequent itemsets and three directional rules**. Support 0.003 means at least **29 of 9,399 training baskets**, stronger than the separate count-ten floor. The other rules are **fruit/vegetable juice -> rolls/buns** (39 joint baskets, support 0.4149%, confidence 11.3703%, lift 1.0961) and **pip fruit -> rolls/buns** (41 joint baskets, support 0.4362%, confidence 10.7895%, lift 1.0401).

## Stage 5: Interpretation and Evaluation — Are the rules useful?

A list of association rules is not yet proof of a good recommendation system. To measure whether the rules help with a clearly defined task, I created an **offline basket-completion test**.

For every basket with at least two distinct items, I hide one randomly selected product and present the remaining products as a partial basket. Then I check whether the hidden item appears among the model's top three suggestions.

I compare three approaches:

1. A baseline that always suggests the most popular training products not already in the basket.
2. Association rules alone, which may produce no answer when no rule matches.
3. Association rules with a popularity fallback for uncovered recommendation slots.

An important separate metric is **rule coverage**: the share of eligible baskets for which at least one rule can produce a suggestion. A model that succeeds only on a small fraction of baskets is not operationally useful simply because its successful cases look impressive.

![Held-out policy comparison](../artifacts/figures/holdout_policy_comparison.png)

*Figure 4. Later-period hit@3 for the frozen policies.* Both hybrid and popularity hit **510 of 2,757** eligible cases. Rules alone hit **nine**.

| Policy | Hit count / eligible baskets | Hit@3 | Rule coverage |
|---|---:|---:|---:|
| Popularity top-3 baseline | 510 / 2757 | 18.498368% | 0.000000% |
| Apriori rules only | 9 / 2757 | 0.326442% | 9.140370% |
| Apriori rules + popularity fallback | 510 / 2757 | 18.498368% | 9.140370% |

**The rule policy did not outperform popularity.** Rules can suggest something for only **252/2,757 baskets (9.1404%)**. More strongly, every hybrid recommendation set equals the popularity set on these cases; the rules mostly reorder products already popular enough to be suggested. Aggregate equality is therefore not concealing a set of hybrid-only successes. This is a measured negative finding, not a reason to search the exposed test for better thresholds.

The original uploaded test metrics were visible before the review revisions. Later runs keep the original source, date cuts, rule formula, threshold grid and masking seeds, and reproduce the same policy results. They are **reproducibility checks on an exposed window**, not fresh independent confirmations. No tuning followed the weak result.

A conditional member-cluster bootstrap with **500** draws gives a **95% interval of 17.21%-19.91%** for popularity/hybrid hit@3, holding rules and hidden items fixed. The paired difference is zero in every draw because the observed outcomes match. That does not prove population equivalence. Resampling members assumes exchangeable clusters and omits shared calendar effects, new masking draws, model selection and future changes.

There is one major caveat. The withheld product comes from an already completed basket. The dataset does not tell us which item was picked first, whether any suggestions were shown, or whether a recommendation could have caused an additional purchase. This experiment measures **within-basket pattern completion**, not real user response or revenue lift.

I also checked how the leading rules behaved in the later test period. If a product association is strong in training but weak or rare in later baskets, that is a warning that the relationship may not transfer reliably.

![Temporal stability of learned rules](../artifacts/figures/temporal_rule_stability.png)

*Figure 5. Training versus test confidence for the same frozen rules.* All three later-period lifts are **below one**: **0.6590** for juice -> rolls/buns, **0.7254** for beer -> whole milk, and **0.5207** for pip fruit -> rolls/buns. The juice rule has only **six** joint test baskets. Beer -> milk retains similar confidence but loses positive lift as milk becomes more common; stable confidence alone can be misleading.

## From knowledge discovery to a responsible retail experiment

The project exports a portable JSON rule bundle and includes a small local interface that can suggest products based on an existing basket. This is a demonstration, not a commercial recommendation service.

For this offline proxy, the simpler popularity baseline is the supported choice: extra rule logic adds no measured hit@3 value. Any current rule remains an exploratory retail hypothesis, not a demonstrated improvement. A future controlled experiment would need fresh receipt-level evidence and a justified intervention. For example, a store might randomly assign visitors to see a contextual basket suggestion or no suggestion, then measure incremental purchases, basket margin, and negative effects such as extra checkout friction. It should account for inventory availability and avoid targeting customers using sensitive personal information.

A successful offline rule could still disappoint in production. Perhaps the recommended item is already familiar to the customer, has low margin, is temporarily unavailable, or appears in the basket only because of an unobserved promotion. Those possibilities cannot be resolved from the transaction CSV alone.

## Limitations and future improvements

The strongest limitation is the absence of genuine receipt identifiers and purchase order information. Grouping items by member and date may merge separate shopping trips. Binary presence also loses quantities and spending value. Short baskets can limit rule coverage, while a popularity fallback can hide the fact that association rules contribute little on many visits.

The data represent a particular historical retail setting, so seasonality, assortment changes and customer behavior can all affect performance. Mining many rules also creates a risk of finding accidental relationships. Future work should use verified receipts, real session sequences, prices, margins, and more recent observations. A controlled business experiment is essential before claiming financial value.

## Conclusion

This project demonstrates how KDD turns raw transactional records into an organized process: select the appropriate data, clean it carefully, reconstruct baskets, discover interpretable rules, and evaluate those rules on a later period.

The most useful lesson is methodological. **Finding a pattern is only the start.** A reliable data mining project must explain the unit of analysis, compare against simple baselines, distinguish correlation from causation, report rule coverage, and preserve the limitations of its evaluation task.

*Code/evidence: [executed notebook](../notebooks/01_KDD_Groceries_Market_Basket.ipynb), [technical report](KDD_Report.md), [validation record](REPORT_VALIDATION.md). Publication URLs should point to the verified final repository after upload; no live retail service is claimed.*

*Dataset:* [Groceries dataset by Heeral Dedhia on Kaggle](https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset).


*Implementation and review disclosure:* Codex assisted with code, writing and two sequential review/revision rounds per stage. The final notebook executed all 16 code cells on the actual Kaggle CSV, and 46 automated tests passed, including direct itemset/rule arithmetic, every masked-case outcome, JSON CLI and local Streamlit interaction. These were same-session Codex reviews, not independent Claude/GPT-5 feedback or student manual sign-off. [The review summary](../reviews/KDD_Final_Review_Summary.md) preserves sources and unresolved steps. The video walkthrough remains deferred.
