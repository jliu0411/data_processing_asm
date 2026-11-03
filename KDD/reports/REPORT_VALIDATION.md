# KDD report, Medium article and review validation

Verified November 3, 2026 by Codex (GPT-6-based coding agent; exact backend ID unavailable). This is automated/AI verification of actual evidence, not student manual sign-off or independent external review. Canonical [summary.json](../artifacts/metrics/summary.json) was generated at 2026-11-03T19:51:42.849097+00:00. No new mining settings, dates, masks or rankings were chosen to improve the exposed test.

## Source and dataset statistics

The actual public Kaggle CSV was independently acquired by dataset API; SHA-256 matches the original uploaded run: `009a65ac0b8d8679b2a3fbc6c491aea307a42ad928f348c5add75e899c9c54fd`. [Source identity](../artifacts/metrics/source_identity.json) records URL/method, original schema, exact 38,765 rows and match. Dataset page is reachable but dynamic; locally acquired bytes are the empirical authority.

| Reported result | Verified value | Primary source |
|---|---|---|
| Raw/clean presence lines | 38,765 /38,006 | [Quality audit](../artifacts/metrics/data_quality_audit.json) |
| Invalid/null exclusions | 0 /0 | Same audit; original source and edge tests |
| Presence repeats collapsed | 759; not labelled errors or inferred quantities | [Collapse lineage](../artifacts/metrics/presence_collapse_lineage.csv) and audit |
| Canonicalization | lowercase/trim; real collision map empty; no fuzzy merge | Quality audit and shared cleaning code |
| Members/items/baskets | 3,898 /167 /14,963 | [Dataset summary](../artifacts/metrics/dataset_summary.json) |
| Source dates | 2014-01-01 to 2015-12-30 | Quality audit |
| Train/validation/test baskets | 9,399 /2,771 /2,793 | [Period statistics](../artifacts/metrics/period_basket_statistics.csv) |
| Distinct dates per period | 436 /145 /147 | Same period CSV; disjoint whole-date split |
| Period boundaries | Train ends 2015-03-13; validation 2015-03-14 to 2015-08-05; test 2015-08-06 to 2015-12-30 | Period statistics |
| Singleton/evaluable counts | Singletons 138/31/36; evaluable 9261/2740/2757 | Period statistics |
| Train mean/median basket size | 2.3439 /2 | Period statistics |
| Recurring members | Train/validation 1783; train/test 1811; validation/test 996 | [Transformation audit](../artifacts/metrics/transformation_audit.json) |
| Train popular products | Whole milk 1270 (13.5121%); other vegetables 1017 (10.8203%); rolls/buns 975 (10.3734%) | [Training popularity](../artifacts/metrics/train_item_popularity.csv) |
| Validation/test product coverage | 162/161 distinct products, none unseen in training | [Evaluation vocabulary](../artifacts/metrics/evaluation_vocabulary.json); descriptive only |

Every excluded/collapsed source position is traceable; raw=invalid+collapsed+retained is asserted. Raw members never become recommendation features. Evaluation hashes are reproducibility/cluster keys, not confidentiality guarantees. Same-day trips and quantities cannot be recovered.

## Mining and actual rule arithmetic

Frozen grids/support/confidence/ranking/mask seeds are in [study_protocol.json](../artifacts/metrics/study_protocol.json). Support choices 0.0015/0.003/0.005 and confidence 0.05/0.10/0.15 remain original. Selected support 0.003/confidence 0.10/lift 1.01/joint 10/max-length 3 produces 165 itemsets and 3 directional rules. Support count is at least 29 of 9,399 training baskets; the separate ten-count filter is weaker here.

Sources: [validation grid](../artifacts/metrics/validation_threshold_search.csv), [selection freeze](../artifacts/metrics/selection_frozen.json), [frequent itemsets](../artifacts/metrics/frequent_itemsets.csv) and [association rules](../artifacts/metrics/association_rules.csv). CSVs include JSON item arrays, avoiding ambiguous delimiter-based reconstruction. Every selected itemset count/support was directly checked against actual training baskets; every rule count/support/confidence/lift/leverage was independently recalculated.

| Rule | Train joint | Train support | Train confidence | Train lift | Test joint /antecedents | Test confidence /lift |
|---|---:|---:|---:|---:|---|---|
| juice -> rolls/buns (full product name fruit/vegetable juice) | 39 | 0.004149 | 0.113703 | 1.096093 | 6 /78 | 0.076923 /0.659037 |
| bottled beer -> whole milk | 57 | 0.006064 | 0.146907 | 1.087229 | 22 /151 | 0.145695 /0.725360 |
| pip fruit -> rolls/buns | 41 | 0.004362 | 0.107895 | 1.040105 | 11 /181 | 0.060773 /0.520676 |

[Temporal stability](../artifacts/metrics/holdout_rule_stability.csv) includes consequent counts/base support, low-joint/no-antecedent flags and conditional exact confidence intervals. [Selected validation stability](../artifacts/metrics/selected_rule_validation_stability.csv) is diagnostic, not a new rule filter. All test point lifts fall below 1; the juice rule has only 6 joint cases. No multiplicity-adjusted significance or causal interpretation is claimed.

Generic Apriori count-floor correction is verified against exhaustive fixtures and does not affect the real >=15-count grid. Original-V1 evaluator equivalence and all actual V2/V3 validation metrics are tested. [Mining runtime](../artifacts/metrics/mining_runtime.csv) measures elapsed mining time and peak Python allocations, not total process RSS. Whole-prefix 43.83s versus 6.241s refers to recorded host-specific runs, not universal performance.

## Frozen test comparison and uncertainty

| Policy | Hits /eligible | Hit@3 | Rule coverage |
|---|---:|---:|---:|
| Popularity | 510 /2757 | 0.184983678 | 0.000000000 |
| Rules only | 9 /2757 | 0.003264418 | 0.091403700 |
| Hybrid | 510 /2757 | 0.184983678 | 0.091403700 |

Sources: [policy comparison](../artifacts/metrics/test_policy_comparison.csv), [all masked cases](../artifacts/metrics/test_completion_cases.csv), summary and [independent artifact audit](../validation/review_runs/Phase_05_V3/artifact_validation.json). All 2,757 masks, recommendation lists, exclusions of seen items, hit indicators and coverage values were checked against the saved JSON. Baseline and hybrid sets/hits agree in every case, not only in aggregate. Rules apply to 252 cases and find 9 hidden items.

A 500-draw bootstrap over 1,971 represented member clusters holds rules/masks fixed. [Conditional intervals](../artifacts/metrics/conditional_member_bootstrap.csv) give popularity/hybrid 0.1721-0.1991 and rules-only 0.00144-0.00545. Paired difference 0-0 is degenerate on identical fixed outcomes; it does not prove general equivalence. Member exchangeability, common calendar effects, new masking draws, selection variability and future shifts limit inference. These are not online click, purchase-order, causal, revenue or margin metrics.

Original uploaded test outcomes were seen before revised analysis. [Upload provenance](../reviews/uploaded_provenance.json) records exposure/hash. Source, dates, grids, seeds and rankings are unchanged, and policy results match uploaded values exactly. No replay is labelled an independent clean confirmation and no favorable split/new model is substituted.

## Executions, tests and local inference

- All ten V2/V3 stage runs passed on real data. Prefix code-cell scopes were Selection 2, Preprocessing 4, Transformation 7, Mining 10, Evaluation 16. Full [V2 status](../validation/review_runs/Phase_05_V2/execution_status.json) and [V3 status](../validation/review_runs/Phase_05_V3/execution_status.json) each show 16/16 passed cells. The final notebook retains real V3 output.
- [JUnit XML](../validation/review_runs/Phase_05_V3/unit_tests.xml) reports **46 passing tests**, no failures/errors. Synthetic fixtures test arithmetic/contracts only; their metrics/graphs are not publication findings.
- Artifact audit directly verifies 165 itemsets, 3 rule metrics and 2757 cases, selected hashes, all six PNGs, CLI from a different working directory and unseen-item behavior. Streamlit AppTest loads the actual JSON, selects a product and clicks the suggestion button; this is automated local interaction, not student manual/browser or hosted-service validation.
- [Portable JSON](../artifacts/models/kdd_rule_bundle.json) has validated vocabulary, popularity order, single-item consequents and finite positive metrics/counts. CLI with fruit/vegetable juice/rules-only produces rolls/buns. Unknown-only items give no rules-only result and use explicit popularity fallback if enabled.
- Original uploaded ZIP and every extracted member are preserved byte-for-byte. Original source snapshot contains 29 files; per-stage archives/manifests/diffs and final snapshot preserve revisions without broad Git commits or touching other methodologies.
- Analytical QA utility applied to validation CSV returned 4 PASS, 0 WARN, 0 FAIL (nonempty, no full-null columns, no duplicate rows, valid column names). Custom checks separately verify scientific arithmetic, images/links, manuscript consistency and absence of stale result placeholders; tabular hygiene alone is not scientific validation.

## Figure inventory

| Canonical figure under artifacts/figures | Technical report | Medium article | Data origin |
|---|---|---|---|
| training_items_and_basket_sizes.png | Figure 1 | Figure 1 | Train basket items/sizes, original-09 |
| train_cooccurrence.png | Figure 2 | Figure 2 | Train-only joint counts, original-10 |
| validation_thresholds.png | Figure 3 | Not embedded | Original grid and validation-only hit@3, original-13 |
| rule_strength.png | Figure 4 | Figure 3 | Frozen selected train rules, original-14 |
| holdout_policy_comparison.png | Figure 5 | Figure 4 | Same frozen masked test cases, original-16 |
| temporal_rule_stability.png | Figure 6 | Figure 5 | Unchanged selected rules, later-period counts/confidence, original-17 |

All paths use `../artifacts/figures/` from reports, exist and verify as readable PNGs. No figure comes from synthetic testing. Missing antecedent confidence stays missing rather than plotted as zero. The article is approximately 2,400 words and the report/article agree on source, counts, thresholds, rules, coverage and negative hit@3 finding.

## Remaining manual and unavailable steps

1. Student inspection/sign-off, attribution and full final rendering remain manual. Existing unchecked notebook checklists are not silently signed by the agent.
2. Run the final notebook in Google Colab if required and retain its actual runtime/version output; local Windows kernels do not establish a Colab browser/runtime run. Observed direct scientific versions are not a complete dependency lock.
3. If the course requires genuine GPT-5/Claude or independent reviewers, use [external handoff](../reviews/EXTERNAL_REVIEW_HANDOFF.md). Current ten full critiques are same-agent GPT-6-based Codex with exact prompts/responses/timestamps; no external provider feedback was fabricated.
4. Publish approved files to GitHub and verify relative images; import the Medium article and upload its five images manually. Repository-local evidence links need verified public counterparts after publication. No Git push or Medium publication occurred.
5. Obtain genuine receipts, session order, recent diverse data and prices/margins before stronger retail evaluation. Current evidence gives no causal uplift, profit, fairness or production-readiness approval. Prefer popularity for this evaluated proxy and treat rules as exploratory hypotheses.
6. The video walkthrough remains deferred until all three methodology projects are complete; no video was produced here.

References were checked against the public Kaggle page/API and primary-source metadata. Kaggle page content is dynamic, the AAAI publisher page was access-controlled and the Fayyad author page timed out; the author-hosted Apriori PDF was accessible. Bibliographic references are real, but final human browser checks remain appropriate. No third-party benchmark metrics are copied into the project results.

Delivery assessment: completed educational KDD review/revision and local validation with explicit scientific limitations; not an external-model, student-manual, online-retail or production release sign-off.

Final numerical QA also independently reproduced all four member-cluster bootstrap interval pairs and the 1,971 cluster count from saved case outcomes, within 1e-12. Scientific source metrics and final figures remain byte-identical to the recorded V3 execution.
