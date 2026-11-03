# KDD — Grocery Market Basket Analysis

**Methodology:** Knowledge Discovery in Databases (KDD), five stages: Selection → Preprocessing → Transformation → Data Mining → Interpretation/Evaluation.

**Data source:** [Groceries dataset — Heeral Dedhia on Kaggle](https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset). The public source is commonly described as ~38,765 purchase-line rows with `Member_number`, `Date`, `itemDescription`. **Do not confuse rows with shopping baskets**. A transaction is approximated by grouping distinct items per `(Member_number, Date)` (same-day repeat visits cannot be distinguished).

## Repository contents

```text
KDD/
├── notebooks/01_KDD_Groceries_Market_Basket.ipynb
├── src/kdd_utils.py
├── scripts/recommend.py
├── deployment/app.py
├── tests/test_kdd_utils.py
├── data/README.md
├── artifacts/
│   ├── figures/
│   ├── metrics/
│   └── models/
├── reports/
│   ├── KDD_Report.md
│   ├── Medium_Article_Draft.md
│   └── REPORT_VALIDATION.md
├── reviews/
│   ├── CODEX_KDD_CRITIQUE_WORKFLOW.md
│   └── Phase_01_... / etc.
├── validation/SYNTHETIC_ONLY_smoke_summary.md
└── requirements.txt
```

## Run the full notebook in Google Colab (recommended)

1. Upload `notebooks/01_KDD_Groceries_Market_Basket.ipynb` to [Google Colab](https://colab.research.google.com/).
2. Choose **Runtime → Run all**. The notebook attempts to download the public dataset using KaggleHub. A public GitHub gist mirror is a fallback; if neither is accessible, download `Groceries_dataset.csv` from Kaggle and point `KDD_DATA_PATH` to the file.
3. Verify the printed source provenance, SHA256, row counts and reconstructed baskets before trusting results. A synthetic fixture is only for testing, never for publication.
4. Review the selected thresholds, association rules, charts, frozen held-out hit@3 comparison and temporal rule stability.
5. Download generated `KDD_generated_artifacts.zip` using **Colab Files sidebar**, or a **new Colab cell**:

```python
from google.colab import files
files.download('KDD_generated_artifacts.zip')
```

6. Extract the ZIP and copy its `figures/`, `metrics/` and `models/` contents into `KDD/artifacts/`, keeping this project's artifact structure.
7. Complete both actual critique-and-revision rounds for each of the five KDD stages. Use `reviews/CODEX_KDD_CRITIQUE_WORKFLOW.md` as the reproducible workflow, but ensure that *actual GPT-5 or Claude* performs reviews if your professor requires one of those models.
8. The report and Medium draft now contain verified real V3 results; inspect them and finalize publication rendering. Video recording is deferred until the three methodology projects are finished.

## Quick local tests

```bash
python -m pytest -q tests/test_kdd_utils.py
```

The project supplies a **synthetic-only** end-to-end notebook smoke test in `validation/run_synthetic_smoke.py`. This demonstrates code execution but **does not measure real dataset performance**.

## Demonstrate recommendation rules

After copying real outputs into `artifacts/`:

```bash
python -m scripts.recommend --basket 'whole milk,yogurt' --top 3
streamlit run deployment/app.py
```

The JSON model contains directional rules, product names and a training-popularity fallback. This is a local demonstration only; it is **not** an online or causal recommendation experiment.

## Methods and limitations

- Custom transparent Apriori with frequency counts and the Apriori anti-monotonicity principle.
- Directional support, confidence, lift, leverage and minimum joint count.
- Date-disjoint chronological 60/20/20 train/validation/test partitions.
- Support/confidence selected on **validation** basket-completion hit@3, not on final test.
- Comparison with popularity-only top-3, rules-only, and rules with popularity fallback.
- Rule coverage and later-period stability as distinct, descriptive metrics.
- A simulated *hold-one-item-out* within-basket evaluation measures **offline basket completion** only. There is no genuine purchase sequence, revenue uplift, recommendation acceptances or causal evidence.

## References

- Kaggle dataset: https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset
- Fayyad, Piatetsky-Shapiro and Smyth (1996): *From Data Mining to Knowledge Discovery in Databases*.
- Agrawal and Srikant (1994): *Fast Algorithms for Mining Association Rules*, VLDB.


## Verified review and actual results - November 3, 2026

[Final five-stage review](reviews/KDD_Final_Review_Summary.md) records ten actual same-session Codex critiques, V2/V3 changes/tests and original/per-version archives, manifests and source diffs. Codex is GPT-6-based here, exact backend ID unavailable; independent Claude/GPT-5 feedback remains a separate course requirement if specifically imposed. See [external handoff](reviews/EXTERNAL_REVIEW_HANDOFF.md).

The actual CSV was acquired directly through Kaggle's public API and matches the uploaded source SHA-256. It has 38,765 lines, zero invalid exclusions and 759 repeated member/date/item lines collapsed only for presence. There are 14,963 baskets, 3,898 members and 167 products; whole-date training/validation/test sizes are 9,399/2,771/2,793. No receipt IDs or within-basket order are invented.

Frozen support 0.003/confidence 0.10/lift 1.01/joint 10/max-length 3 selects 165 itemsets and 3 rules. On 2,757 eligible test baskets, popularity and hybrid each hit 510 (18.4984%); rules-only hits 9 (0.3264%), coverage 252 (9.1404%). Every hybrid recommendation set equals popularity. All three test point lifts are below 1. The current rules add no demonstrated offline top-3 value, and no causal sales benefit follows.

The uploaded original test outcomes were visible before revisions. Later runs keep the original source, cuts, grids, masking seeds and ranking; they are evidence/reproducibility checks, not independent confirmation. Original ZIP and extracted figures/metrics/model remain unchanged in reports/. Canonical artifacts/ contains actual V3 output and new diagnostics.

Ten sequential fresh-kernel stage runs passed; both complete evaluation versions executed 16/16 code cells. Forty-six final automated tests passed. Independent checks cover every itemset/rule count, every mask/recommendation/hit, selected hashes, JSON schema, actual CLI from another directory, unknown items and interactive Streamlit AppTest. The final notebook contains actual local executed output. No synthetic performance appears in the real reports.

From KDD/ with dependencies and a Jupyter kernel installed:

```powershell
python -m pytest -q tests
python scripts/execute_review.py --stage replay --through 23
python scripts/validate_results.py --stage replay
python scripts/recommend.py --basket 'fruit/vegetable juice' --rules-only
streamlit run deployment/app.py
```

The helper uses the workspace .review_runtime if present, otherwise installed nbformat/nbclient/ipykernel. requirements-validated-local.txt records observed direct scientific versions, not a full lock or verified Colab environment. Replay outputs stay isolated under validation/review_runs; canonical/original artifacts are not overwritten. Verified outputs are no longer ignored by Git, while data/raw remains excluded. No Git push or public deployment was performed.

Student manual inspection, Colab execution, required genuine external-model reviews, GitHub/Medium publication and final rendering remain separate. Video work is deferred.
