# Validation evidence

## Current real-data review ? 2026-11-03

`review_runs/V2` and `review_runs/V3` contain separate real-data fresh-kernel notebook outputs and execution status. Both completed all 17 code cells on the official checksum-matched IBM CSV. V2 has a preserved failed first attempt and a successful corrected execution. `review_runs/V3/unit_tests.xml` records 19 passing automated tests. The Streamlit AppTest verifies initial app rendering and actual compatible bundle loading; browser upload interaction was not manually exercised. Shared scoring and CLI were exercised with real rows and invalid inputs.

`artifact_validation.json` in each run recomputes metrics from ID-free saved test predictions, checks confusion/top-decile results, verifies PNG files, compares loaded/direct predictions, rejects invalid input, handles unseen categories, and runs CLI scoring from a different working directory. Original upload fails to load in sklearn 1.8.0; `review_runs/legacy_bundle_validation.json` documents its successful separate validation in sklearn 1.6.1, including all 1,409 test-row metrics and saved three-row inference output.

These executions are local Windows checks, not Google Colab runs. The test partition had been exposed through EDA and prior reports; repeated runs reproduce a frozen design and are not fresh independent tests. No human manual verification or hosted service is asserted.

## Historical synthetic validation record (preserved below)

The following text describes earlier project generation only. Its statement that real-data execution was unavailable is superseded by the current evidence above. Synthetic results remain excluded from actual Telco performance claims.

# Validation summary — do not confuse synthetic smoke test with empirical evaluation

**Dataset actually used in validation:** generated from `tests/make_synthetic_fixture.py`, with 720 fake records and invented labels. These results MUST NOT be used as measured IBM/Kaggle dataset results or evidence of model quality.

**Tests performed:**

1. `pytest -q tests/test_features.py`: **3 passed**.
2. `NotebookClient.execute()` on `notebooks/01_CRISP_DM_Telco_Churn.ipynb` using `TELCO_DATA_PATH=/tmp/telco_synthetic_fixture.csv`, and `TELCO_ARTIFACT_DIR=/tmp/telco_synthetic_artifacts`: **all 31 notebook cells completed**.
3. `scripts/predict_batch.py` using the synthetic-fitted bundle: **720 rows scored**, predictions saved to a temporary test location only.
4. Static notebook validation through `nbformat.validate`: passed.
5. External GPT-5 or Claude critical reviews: **not conducted**; complete the evidence logs in `reviews/` after running the actual data.
6. Execution with the actual public IBM dataset: **not conducted here** because the sandbox has no network access and the file was not provided. Run the notebook in Colab, verify the source/hash and archive outputs.

**First test incident:** EDA plotting in the first build failed because of a seaborn/matplotlib compatibility issue. Replaced the problematic chart calls with Matplotlib and retested.

**Second test incident:** repeated notebook runs encountered excessive parallel-resource use and a blocking Colab-download helper outside Colab. Set numerical model/search/importance operations to single workers and made artifact download manual. Final run passed. These failures and revisions are *engineering QA*, not the assignment's required independent GPT-5/Claude critique sessions.

**Synthetic executed notebook:** `synthetic_smoketest_executed.ipynb` is included solely as code-path proof. Its metrics and plots describe **fictional data** and should not be copied into research reports or Medium articles.
