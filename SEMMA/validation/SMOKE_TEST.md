> Historical synthetic record retained below. It does not supply any reported fraud-model performance. Real-data V2/V3 execution now exists separately in review_runs/Phase_5_V2 and Phase_5_V3; see the final review summary and reports/REPORT_VALIDATION.md. Original statements about unavailable data refer to the initial build only.

# Engineering validation record — synthetic-only

## Actions performed

- Created a temporary, fully **synthetic** dataset of 3,200 rows with the expected `Time`, `V1`–`V28`, `Amount`, and `Class` schema. This contains 278 algorithmically generated positive labels and is **not** the actual ULB fraud population.
- Executed all **15 code cells** in `01_SEMMA_Credit_Card_Fraud.ipynb` using Jupyter `nbclient`, with `SEMMA_SMOKE_TEST=1` and temporary artifact paths, avoiding network requests.
- **All 15 notebook code cells completed with zero errors.** Artifacts, graphs and serialized sklearn pipeline were created for the synthetic fixture; notebook inference reload assertion succeeded.
- Ran `pytest -q tests/test_fraud_utils.py`: **8 passed**. One benign warning occurred when testing average precision on a no-positive illustrative label list.
- The public dataset **was not downloaded or evaluated** in this execution environment because outbound DNS access was unavailable. **No synthetic test metric is a real model performance claim.**

## Remaining verification

Run the actual dataset in Google Colab, verify 284,807 rows and 492 positive labels, inspect holdout AP/precision/recall/false-positive workload, and fill `reports/SEMMA_Report.md` and `reports/Medium_Article_Draft.md` using the generated **real** metrics and figures. Complete two bona fide critique/revision rounds for each SEMMA phase and preserve original transcripts.
