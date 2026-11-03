# KDD — Verified execution result summary

Data source: Direct public Kaggle dataset API download; https://www.kaggle.com/api/v1/datasets/download/heeraldedhia/groceries-dataset
Purchase lines: 38,765
Reconstructed baskets: 14,963
Train/validation/test: 9,399/2,771/2,793
Selected support/confidence: 0.0030/0.100
Number of mined frequent itemsets: 165
Number of directional rules: 3
Test evaluable multi-item baskets: 2,757

## Frozen held-out basket-completion metrics

- Popularity top-3 baseline: hit@3=0.1850; rule coverage=0.0000
- Apriori rules only: hit@3=0.0033; rule coverage=0.0914
- Apriori rules + popularity fallback: hit@3=0.1850; rule coverage=0.0914

These are offline within-basket tests; not observed recommendation click-through, purchase uplift, or revenue.
KDD stages: Selection, Preprocessing, Transformation, Data Mining, Interpretation/Evaluation.
