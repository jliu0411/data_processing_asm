# SEMMA — Credit Card Fraud Detection

A separate, Google Colab-ready graduate data mining project implementing **Sample → Explore → Modify → Model → Assess** on the original ULB credit-card fraud dataset. The dataset and project are distinct from the CRISP-DM Telco churn project.

## Files

- `notebooks/01_SEMMA_Credit_Card_Fraud.ipynb` — **self-contained Colab notebook**, including data download, temporal CV, assessment, charts, model bundle and ZIP export
- `reports/SEMMA_Report.md` — five-phase technical report populated from verified corrected V3 artifacts
- `reports/Medium_Article_Draft.md` — Medium draft updated with real results, figures and limitations
- `reviews/` — ten actual Codex critiques, per-phase V2/V3 revision logs, prompts, source snapshots and final review summary
- `src/fraud_utils.py` — input audit and metric utilities
- `scripts/predict_batch.py` — replay inference using the saved model and **anonymized PCA-feature inputs**
- `tests/` — fast unit tests
- `artifacts/` — output location; verified corrected V3 outputs; original uploaded results remain separate under reports/generated_artifacts
- `validation/SMOKE_TEST.md` — local engineering test log (synthetic data **only**)

## Data source

- [Original ULB/Kaggle data](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) — 284,807 transactions / 492 fraud labels; `Time`, `V1`–`V28`, `Amount`, `Class`.
- [TensorFlow tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) uses the [Google-hosted CSV mirror](https://storage.googleapis.com/download.tensorflow.org/data/creditcard.csv) that the notebook downloads automatically.
- [SAS reference for SEMMA](https://support.sas.com/documentation/cdl/en/emcs/66392/HTML/default/n0pejm83csbja4n1xueveo2uoujy.htm).

The original 150-MB dataset is **not** redistributed in this project ZIP.

## Run the project in Google Colab

1. Download `notebooks/01_SEMMA_Credit_Card_Fraud.ipynb` and import it at https://colab.research.google.com/.
2. Choose **Runtime → Run all**. The notebook downloads the public CSV mirror (about 151 MB). It requires internet access. A first full run may take several minutes because the notebook performs time-aware cross-validation of four candidate configurations.
3. If the public mirror is blocked, download `creditcard.csv` from Kaggle, upload it into the Colab runtime using **Files**, and set environment variable `SEMMA_DATA_PATH` to the actual uploaded CSV path **before** running the data-loading cell. The default is `data/raw/creditcard.csv`.
4. Check the section **Phase 5 — ASSESS**, especially the *frozen chronological test performance*, confusion counts, workload and calibration. Verify that the dataset has 284,807 rows and 492 fraud cases.
5. At the end, download `SEMMA_generated_artifacts.zip` using Colab's **Files** panel or a new cell:

   ```python
   from google.colab import files
   files.download('SEMMA_generated_artifacts.zip')
   ```

6. Extract its `figures/`, `metrics/`, `models/` into your local project `artifacts/` folder. In particular, use `artifacts/metrics/summary.json` as the single source of truth for final report and article numbers.
7. Complete genuine critiques and revisions in `reviews/` (two rounds per phase), then update the report and Medium article with the **real metrics and exported graphs**. See `reviews/CODEX_SEMMA_CRITIQUE_WORKFLOW.md` for a structured Codex prompt.
8. Run tests and commit to GitHub. Defer YouTube recording until the three methodology projects have been completed.

## Local commands

```bash
python -m pip install -r requirements.txt
python -m pytest -q tests
# After notebook has saved artifacts/models/fraud_bundle.joblib:
python scripts/predict_batch.py --csv your_anonymized_input.csv --out scored.csv
```

**Important:** `predict_batch.py` requires the same anonymized `V1`–`V28` PCA inputs as the ULB data. The source PCA transformation is unavailable; this is an educational batch replay, **not a real card-payment integration**.

## Experiment boundaries and integrity

The latest 20% of rows by `Time` are reserved for final test; no model or threshold decisions use those outcomes. The 60% train / 20% validation / 20% test split is **not stratified**, because realistic time order is the focus. CV uses expanding windows on train only. Sampling produces a train-only EDA sample, while modeling retains the full scarce-positive training segment. Class weighting addresses scarcity in training but may impair probability calibration. AP is the primary selection criterion, with F2 threshold picked on validation; fixed 0.5%/1% review queue scenarios are included. Changes after viewing holdout performance should explicitly disclose test-set reuse; do not silently move the goalposts.

The report and Medium draft now use actual corrected V3 real-data outputs; source identity, execution and consistency evidence are recorded in reports/REPORT_VALIDATION.md. Student manual/Colab checks and any required external-model sessions remain separate.


## Completed review and real-data validation - November 3, 2026

Start with [SEMMA_Final_Review_Summary.md](reviews/SEMMA_Final_Review_Summary.md). Each phase has two sequential Codex critiques with exact prompts/responses, timestamps, V2/V3 corrections and source checkpoints. These are one GPT-6-based Codex reviewer, not independent Claude/GPT-5 sessions. See [external review handoff](reviews/EXTERNAL_REVIEW_HANDOFF.md) if exact external models are required.

The real 284,807-row/492-fraud CSV was downloaded from the cited public mirror and SHA-256 recorded. Identical Time values remain within a single train/validation/test partition and a single side of each CV fold. Actual split sizes are 170,888/56,957/56,962 (360/57/75 fraud labels). Exploratory feature work uses training only; the 25,000-row EDA sample contains 62 fraud labels. No duplicate-looking rows are automatically removed.

Original uploaded V1 results were exposed before final review assessment. The corrected test window remains Time 145248-172792, unchanged from V1. All later checks are corrected-protocol replays, not fresh independent evaluations; no favorable replacement window was chosen. Candidate families/configurations and validation AP/F2 selection rules remain fixed.

Final selected model: **LogReg_C0.1**, exact threshold **0.9998121282467486**. Test AP **0.746075**, ROC-AUC **0.981808**, precision **0.757143**, recall **0.706667**; 17 false positives and 22 misses. Top 0.5% queue captures 64/75 fraud labels. **Probability quality is poor:** model Brier 0.024062 exceeds prior baseline 0.001316. Scores are not certified fraud probabilities or estimates of financial benefit.

Both full Assess revisions executed 15/15 code cells on real data; **31 final tests passed**. [Artifact validation](validation/review_runs/Phase_5_V3/artifact_validation.json) matches all test scores/metrics, saved inference and CLI output. Original sklearn 1.6.1 bundle is unchanged and passes in a matching isolated runtime; corrected canonical bundle uses recorded sklearn 1.8.0 dependencies. Neither can generate the missing source PCA representation from raw payments.

The final notebook contains actual executed local output. Google Colab-specific execution, student manual inspection, public publication and production deployment are not certified. No video walkthrough was created; that work remains deferred.

From the SEMMA project root, with notebook/kernel dependencies installed:

```powershell
python -m pytest tests -q
python scripts/execute_review.py --stage replay --through 23
python scripts/validate_results.py --stage replay
```

The replay helper uses the workspace-local .review_runtime when present; otherwise install nbformat, nbclient and ipykernel in your active environment. Observed direct scientific dependencies are in requirements-validated-local.txt; this is a local version snapshot, not a full transitive lock or verified Colab environment. Replay outputs are isolated under validation/review_runs; canonical artifacts and original upload are not overwritten. Only trusted local joblib bundles may be loaded.
