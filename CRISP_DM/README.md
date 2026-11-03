# CRISP-DM — Telco Customer Churn (Project 1 of 3)

This is the first of three **different** Kaggle-based methodology projects. The present folder implements all **six CRISP-DM phases** with an executable Colab-compatible notebook, cross-validated machine learning, held-out evaluation, save/reload inference, monitoring plan, documentation, and recorded two-round Codex reviews plus article drafts.

## Start in Google Colab

1. Upload/open `notebooks/01_CRISP_DM_Telco_Churn.ipynb` in [Google Colab](https://colab.research.google.com/), or commit the project to GitHub and use the Colab **GitHub** tab.
2. Runtime → Run all. The notebook downloads the IBM dataset from the public URL (or set `TELCO_DATA_PATH` to a local CSV path).
3. The notebook creates `artifacts/figures/`, `artifacts/metrics/`, and `artifacts/models/` in the runtime working directory. Download the generated `artifacts` directory, or copy it to Drive, and place it in this project before committing. Colab temporary files are not automatically committed to GitHub.
4. Inspect the metrics, chart annotations, model inputs and batch-prediction demo. Add verified numerical findings to `reports/CRISP_DM_Report.md` and `reports/Medium_Article_Draft.md`.
5. Use the phase-specific prompts in `reviews/` with **GPT-5 or Claude**. Save the actual prompts, critiques, corrections, and second critiques. The prepared templates are NOT evidence of those external sessions.
6. Optionally run the deployment demo with `streamlit run deployment/app.py` from the project root (after an exported bundle exists).

## Reproducible input

- Kaggle dataset: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- IBM source: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
- IBM source file expected SHA-256: `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`
- Source file: `data/raw/Telco-Customer-Churn.csv`, downloaded by notebook. The CSV was retrieved and checksum-verified during the 2026-11-03 review; it remains ignored by Git and can be downloaded again by the notebook.

## Model design

- Data: cross-sectional educational sample; label `Churn`.
- Split: stratified **60% train / 20% validation / 20% test excluded from fitting and selection (full-data EDA exposure is disclosed)**, `random_state=42`.
- Feature preprocessing: sklearn pipelines (training-fold imputation, scaling, and one-hot encoding). `customerID` is excluded.
- Baseline: majority-class dummy classifier.
- Candidate models: balanced logistic regression, balanced random forest, each tuned by three-fold training-only CV on average precision.
- Selection: validation average precision; decision threshold chosen by validation F2; frozen before test evaluation.
- Metrics: precision, recall, F1, F2, accuracy, ROC-AUC, average precision, Brier score, top-decile lift, subgroup diagnostic, and charts.
- Deployment: model artifact + schema + Streamlit CSV upload scoring demo; future production requirements documented.

## Contents

| Directory | Description |
|---|---|
| `notebooks/` | All six phases in one Colab notebook |
| `src/` | Shared deterministic feature engineering used by demo |
| `deployment/` | Optional Streamlit prototype for batch CSV scoring |
| `artifacts/` | Created when notebook runs on the actual dataset (placeholder `.gitkeep` in the bundle) |
| `reports/` | Detailed report, Medium draft, video outline, deployment/monitoring plan |
| `reviews/` | Six separate two-round Codex reviews, V1/V2/V3 snapshots, revision evidence and final summary |
| `tests/` | Synthetic fixture regression tests (NOT actual dataset evaluation) |
| `validation/` | Original synthetic record plus separately labelled real-data V2/V3 executions and model-compatibility evidence |

## Local install

```bash
python -m pip install -r requirements.txt
jupyter notebook notebooks/01_CRISP_DM_Telco_Churn.ipynb
pytest -q tests/
# after notebook exports artifacts/models/churn_bundle.joblib:
streamlit run deployment/app.py
```

## Claims and limitations

The sample data represents customer attributes and observed churn labels. Random splits measure in-sample-family discrimination; there is no temporal validation or randomized outreach intervention. No uplift/ROI or real-world deployment is claimed. Uploaded CSVs may contain sensitive information; this demo does not require or store customer IDs and is intended only for locally trusted use. Never unpickle untrusted joblib files.

## Submission checklist

- [ ] Run complete Colab on IBM/Kaggle dataset; save real outputs and figures.
- [ ] Inspect code manually and run tests; screenshot actual execution.
- [ ] Run real GPT-5 or Claude critiques **twice per phase** and archive prompts + responses + applied changes.
- [ ] Complete and publish original Medium article; replace placeholder statements with real data.
- [ ] Record and link walkthrough video; demonstrate the notebook, outputs, and demo app.
- [ ] Commit final outputs to GitHub; supply links in root repository README.


## Verified review status ? 2026-11-03

Start with [the final six-phase review](reviews/CRISP_DM_Final_Review_Summary.md). V1/V2 source snapshots preserve the original and intermediate work. The final notebook contains actual V3 local executed outputs: 17/17 code cells passed on the real 7,043-row IBM CSV. Nineteen automated tests passed, including Streamlit app loading. No student manual checklist or Google Colab execution is claimed complete.

Canonical `artifacts/` now contains the locally regenerated, validated sklearn 1.8.0 bundle and evidence. `reports/generated_artifacts/` preserves the unchanged uploaded sklearn 1.6.1 artifacts. Those old model bytes require a matching runtime; they failed in 1.8.0 and were successfully checked separately under Python 3.13/sklearn 1.6.1. Do not patch sklearn internals to bypass loading errors.

Test metrics reproduced the supplied values: ROC-AUC 0.8427, AP 0.6334, precision 0.4335, recall 0.9332 at threshold 0.300. Earlier full-sample EDA and prior metric exposure limit strict holdout independence. Review reruns preserve the model/split/selection design and are reproducibility checks, not independent model validations.

To reproduce the observed local direct dependency versions, use `requirements-validated-local.txt` with a suitable Python 3.14 environment. It is a local version snapshot, not a complete transitive lock or a verified Colab environment. The broad original requirements remain available. For a fresh-kernel notebook replay with nbclient installed:

```powershell
python scripts/execute_review_notebook.py --stage V3
python scripts/validate_review_artifacts.py --stage V3
python -m pytest tests -q
streamlit run deployment/app.py
```

The replay helper uses `.review_runtime` when present; otherwise it uses installed Jupyter dependencies. Two sequential same-session Codex review rounds are recorded for each phase. They do not substitute for external reviews by particular models if required by the instructor. Publication, video links, prospective data, campaign economics and production launch remain outstanding.
