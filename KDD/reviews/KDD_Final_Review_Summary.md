# KDD final five-stage review and revision summary

Date: November 3, 2026. Actual reviewer/implementer: **Codex, a GPT-6-based coding agent; exact backend ID unavailable**. This was a rigorous expert-style review, not a claim of professor credentials. Ten real critiques were performed sequentially by the same agent: V1 review -> implemented/executed V2 -> V2 review -> implemented/executed V3 for each stage. No independent Claude/GPT-5 conversation or student manual verification is invented.

## Executive finding

The actual Kaggle CSV was acquired through its public dataset API. Its SHA-256 exactly matches the user's uploaded real-data artifacts: `009a65ac0b8d8679b2a3fbc6c491aea307a42ad928f348c5add75e899c9c54fd`. Original source and upload were preserved before edits; unrelated workspace changes were left untouched. The canonical study reproduces **38,765 lines, 38,006 distinct product-presence rows, 3,898 members, 167 products and 14,963 proxy baskets**.

The unchanged original grid selects support **0.003**, confidence **0.10**, lift **1.01**, joint count **10**, maximum itemset length **3**: **165 frequent itemsets and three rules**. On **2,757** masked multi-item test baskets, hybrid and popularity each hit **510 (18.4984%)**, rules alone hit **nine (0.3264%)**, and rules cover **252 (9.1404%)**. Every hybrid recommendation set and hit vector matches popularity. **There is no observed top-3 gain from the selected rule logic.** All three test rule lifts are below 1; associations are exploratory, not demonstrated cross-sell impact.

Final real-data notebook execution completed **16/16 code cells**, and **46 automated tests passed**. Independent verification directly counts every itemset and rule and reproduces all 2,757 masks/recommendations/outcomes. Actual JSON/CLI inference and interactive Streamlit AppTest pass. Original uploaded outcomes were exposed before revisions; later fixed-protocol replay is not a new independent test. No dates, grids, scoring formula or masking seeds were changed to improve results.

## Preservation and review evidence

[Original archive](version_snapshots/V1_original.zip) and [manifest](version_snapshots/V1_manifest.json) preserve **29 files**, including the uploaded ZIP, before edits. Git status showed unrelated user changes/untracked projects, so an explicit source snapshot was used instead of a broad commit. Each stage has exact phase prompt/round instructions, full actual response, UTC timestamp, severity/evidence table, score, V2/V3 changes and successful execution records. Source archives/manifests and unified diffs are in `version_snapshots/Phase_NN_V2/V3.*`.

The original test exposure and archive hash are recorded in [uploaded provenance](uploaded_provenance.json). Extracted original figures, JSON model and metrics remain byte-preserved under `reports/generated_artifacts/`. Canonical `artifacts/` contains actual revised V3 outputs, not synthetic fixtures or substituted datasets. Completed review history is not overwritten during final editorial integration.

## Stage scores and substantive corrections

Scores are **subjective AI assessments** of methodology, correctness, evidence and reproducibility, not empirical metrics, independent consensus, predetermined score targets or predicted grades. Equal scores are retained when better checks do not remove intrinsic limits.

| Stage | V1 | V2 | V3 | Critique1 -> V2 | Critique2 -> V3 |
|---|---:|---:|---:|---|---|
| Selection | 7.0 | 8.0 | 8.5 | >=100-row schema gate and cached-source ambiguity -> exact Kaggle identity/schema/shape evidence | Missing protocol/exposure/environment freeze -> original grids, seeds, ranking, negative-result disposition and runtime recorded |
| Preprocessing | 7.0 | 8.0 | 8.5 | No exclusion/canonicalization lineage -> reasons/positions, collisions, strict input and AST parity | Collapsed row positions lacked retained representative -> complete mapping and row reconciliation |
| Transformation | 8.0 | 8.5 | 8.5 | Correct basket/day split but incomplete eligibility/member evidence -> full period/overlap/digest exports | Public helper could drop invalid dates -> explicit NaT/type/fraction guards; actual valid cuts unchanged |
| Data Mining | 7.0 | 8.5 | 8.5 | Undocumented count floor, ambiguous mixed labels, limited arithmetic tests -> explicit min_count, typed labels, exhaustive counts/directional metrics | Redundant conversions/ranking and missing selected freeze -> cached equivalent evaluation, baseline, deterministic ties and rule/source hashes |
| Interpretation/Evaluation | 7.0 | 8.5 | 8.5 | Exposed-test wording, aggregate-only evidence and weak prototype contracts -> case-level replay, low-count flags, valid JSON/CLI/app | Missing paired/member uncertainty and conditional equivalence explanation -> cluster intervals, set/discordance audit, conditional confidence intervals and vocabulary/stability diagnostics |

Each phase has `critique_v1.md`, `revision_v2.md`, `critique_v2.md`, `final_v3.md` and honest `Evidence_Log.md`. Read those for the full source-specific responses rather than treating this comparison as a substitute for actual reviews. The report was updated during each V2/V3 step and integrated into a final manuscript after validation.

## Phase-by-phase findings

**1 Selection.** Source was independently downloaded from Kaggle and matched uploaded bytes exactly. The row is a purchase line; the unit remains unique items per member+day. The study protocol froze original support/confidence grids, dates, ranking and seeds before revised mining. Popularity equality is explicitly no demonstrated improvement. Real receipt identity, same-day visits, revenue and population representativeness are unavailable.

**2 Preprocessing.** Day-month-year parsing and lowercase/trim normalization are retained. Actual invalid/null exclusions are zero, and actual normalization collision map is empty. **759** repeated member/date/item lines become presence-only collapse, not alleged errors or inferred quantities. Every source exclusion/collapse can be traced; raw=invalid+collapsed+retained is asserted. Edge cases cover empty/blank/null members/items, invalid dates, leading-zero IDs, distinct products and duplicate headers. No fuzzy normalization or rare-item deletion occurred.

**3 Transformation.** Correct original grouping and whole-date cutoffs were retained. Training/validation/test have **9,399/2,771/2,793 baskets**, **436/145/147 dates**, and **138/31/36 singletons**. Eligible counts are **9,261/2,740/2,757**. Dates are 2014-01-01 through 2015-03-13, 2015-03-14 through 2015-08-05, and 2015-08-06 through 2015-12-30. Training mean/median size is 2.3439/2. Recurring members count 1,783 train/validation, 1,811 train/test, 996 validation/test; identity is not a scoring feature. Validation/test have 162/161 distinct products, none unseen in training. These later-period vocabulary counts are diagnostics, not a reason to change training thresholds.

**4 Data Mining.** Exhaustive fixtures verify all frequent subsets/counts and maximum length across support boundaries. The V1 generic API silently required two baskets even when one occurrence met support. It now exposes `min_count=1`; the real grid requires at least 15 baskets, so its results do not change. Directional confidence/lift/leverage and joint filters are verified against direct counts. Real support 0.003 implies **29** training baskets, making joint 10 redundant as an additional stricter selected gate. No extra method or favorable threshold was added.

Cached evaluation reuses rule records and rankings without changing valid predictions. All nine actual V2/V3 grid results agree, plus V1-reference fixture equivalence. Recorded full prefix time changed **43.83s -> 6.241s** on this host, a descriptive measurement rather than a universal benchmark. The original selected counts/grid metrics remain identical. Mining peak Python allocations and elapsed time are saved for each support setting; these are not total process RSS. Selected rules/popularity/source hashes and validation baseline are saved before assessment.

**5 Interpretation/Evaluation.** Stable seed43 masking hides exactly one item per eligible test basket; no observed basket contains its hidden item. Every case includes observed/hidden names, all three recommendations and outcomes, and pseudonymous member/basket keys rather than raw IDs. Those keys support reproducibility/clustering, not privacy guarantees. All policies are evaluated on identical examples and compare against the same training popularity prior.

## Actual rule and policy findings

| Rule | Train joint / antecedent count | Train confidence / lift | Test joint / antecedent count | Test confidence / lift |
|---|---|---|---|---|
| fruit/vegetable juice -> rolls/buns | 39 /343 | 0.113703 /1.096093 | 6 /78 | 0.076923 /0.659037 |
| bottled beer -> whole milk | 57 /388 | 0.146907 /1.087229 | 22 /151 | 0.145695 /0.725360 |
| pip fruit -> rolls/buns | 41 /380 | 0.107895 /1.040105 | 11 /181 | 0.060773 /0.520676 |

Support denominators are 9,399 train and 2,793 test baskets. The juice rule is flagged for fewer than 10 joint test baskets. Beer->milk confidence is similar across periods while lift reverses as milk's base rate changes; confidence alone is not a stability certificate. No conditional interval or point lift is claimed to establish causal/significant association after multiple comparisons. Selected validation stability is exported descriptively, not used as a new post-test filter.

| Policy | Eligible baskets | Hits | Hit@3 | Rule coverage |
|---|---:|---:|---:|---:|
| Popularity top-3 baseline | 2757 | 510 | 0.184984 | 0.000000 |
| Apriori rules only | 2757 | 9 | 0.003264 | 0.091404 |
| Apriori rules + popularity fallback | 2757 | 510 | 0.184984 | 0.091404 |

The three consequents are already in the top-popularity set. Across every tested case, hybrid adds no new recommendation set or successful outcome. Prefer the simple popularity baseline for this evaluated proxy; the current rule list does not justify added predictive complexity. Negative performance is not evidence that association mining can never help another dataset/task.

## Conditional uncertainty and limitations

A 500-draw member-cluster bootstrap over **1,971** represented members holds rules/masks fixed. Popularity/hybrid 95% interval is **0.1721-0.1991**; rules-only is **0.00144-0.00545**. Paired hybrid-minus-popularity is **0-0** because every fixed outcome agrees, not proof of population equivalence. Member exchangeability is assumed, shared calendar effects/new masks/selection uncertainty are omitted, and this is not an independent repeated experiment. Conditional exact binomial confidence intervals and low-count flags for rule confidence are also exported, with transaction-dependence caveats.

Proxy baskets can merge separate visits. There are no actual receipt sequences, quantities, prices, margins, stock levels, promotion exposures, shown recommendations or acceptance outcomes. Historical member recurrence and changing base rates limit transfer. Multiple discovered rules create selection risks; no multiplicity-adjusted significance is claimed. No calibrated sales probability, financial uplift, fairness approval or causal benefit is measured. Future rule improvements need fresh data rather than tuning this already-exposed final period.

## Executions, tests and prototypes

Ten actual runs completed in stage order: V2/V3 Selection **2** code cells each, Preprocessing **4**, Transformation **7**, Data Mining **10**, and complete Evaluation **16**. Each used a fresh local Windows Jupyter kernel on the real Kaggle CSV. Status, executed notebooks and artifacts are in `validation/review_runs/Phase_NN_V2/V3`. The final notebook includes actual V3 outputs, not a hand-filled execution claim.

[JUnit](../validation/review_runs/Phase_05_V3/unit_tests.xml) records **46 passing tests** with no failed/error cases. Baseline prescribed tests were 13 passes; a workspace-root attempt initially could not import src, while the documented project-root command passed. Added conftest makes repository-root testing work too; this was not misreported as an original algorithm failure.

[Independent artifact audit](../validation/review_runs/Phase_05_V3/artifact_validation.json) verifies all **165 itemsets**, all **three rules** and all **2,757 masked outcomes**, selected hashes, six readable real-data PNGs, CLI from another directory and unseen-item behavior. JSON validation rejects malformed vocabulary/rules/metrics, k and basket types. Streamlit AppTest loads actual JSON, selects a real product and clicks a suggestion. No service was hosted or public retail effectiveness tested. Missing confidence stays unestimable rather than plotted as zero.

## Source changes and deliverables

- `src/kdd_utils.py`: auditable cleaning/collapse lineage, transformation preconditions, explicit Apriori count semantics, valid metrics/typed labels, cached equivalent completion evaluation and inference/stability guards.
- `src/rule_bundle.py`, `scripts/recommend.py`, `deployment/app.py`: validated JSON vocabulary/rules, root-relative loading, safe unknown-item handling and actual local demo.
- Tests: brute-force miner/rules, preprocessing/lineage, dates/fractions/order, full notebook-source parity, V1 evaluator equivalence and actual Streamlit interaction.
- Notebook and canonical artifacts: preserved original protocol, source/runtime/freeze, per-period statistics, resource measurements, complete case evidence, conditional uncertainty and original six figures.
- Reports: populated [technical report](../reports/KDD_Report.md), approximately 2,400-word [Medium article](../reports/Medium_Article_Draft.md) with five actual figures, and [source/consistency validation](../reports/REPORT_VALIDATION.md).
- Reviews: ten exact prompts/responses plus per-stage revisions, score rationale, UTC times, original/per-version snapshots/manifests/diffs and this summary.

## Final disposition and student handoff

The five-stage review/revision and feasible local real-data execution task are complete with the stated limits. If the professor requires external GPT-5/Claude or reviewer independence, that remains outstanding; [EXTERNAL_REVIEW_HANDOFF.md](EXTERNAL_REVIEW_HANDOFF.md) explains how to supply exact prompts/source versions and preserve genuine unedited provider responses/model identity. Do not relabel Codex.

Colab execution, student manual inspection, final publication references/rendering, GitHub push and Medium publication remain manual tasks. Local execution cannot certify a Colab browser/runtime. No publication, broad Git commit or hosted service was performed. The video walkthrough remains deferred until the three methodology projects are complete.

Recommended next work: collect verified receipts/session order, quantities/prices and recent diverse periods; predeclare a stronger realistic evaluation and test a justified merchandising intervention under randomization and governance. Current patterns support hypotheses only; no operational recommendation should be sold as proven revenue uplift.


Final source checkpoint: [Final_V3.zip](version_snapshots/Final_V3.zip), [manifest](version_snapshots/Final_V3_manifest.json), [combined source diff](version_snapshots/Final_V3.diff). Per-stage snapshots and execution outputs remain unchanged.
