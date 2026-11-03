# Dataset access

Source: https://www.kaggle.com/datasets/heeraldedhia/groceries-dataset

The public original dataset is not bundled in this ZIP. The self-contained Colab notebook attempts `kagglehub.dataset_download('heeraldedhia/groceries-dataset')` and, when unavailable, tries a public GitHub gist mirror of the same schema. You can also download it directly from Kaggle, upload it into Colab, and set the `KDD_DATA_PATH` environment variable before running the acquisition cell.

Expected columns: `Member_number`, `Date` (dd-mm-yyyy), `itemDescription`.

A single CSV line is an **item purchase line**, *not* a basket. The preprocessing groups distinct products by customer and date as a proxy basket.

The notebook logs SHA256, row count and source provenance. Always confirm you used the intended real dataset and not the synthetic-only fixture from `validation/`.


Actual review acquisition: public Kaggle dataset API, saved locally as data/raw/Groceries_dataset.csv, with SHA-256 009a65ac0b8d8679b2a3fbc6c491aea307a42ad928f348c5add75e899c9c54fd. Raw bytes match the original uploaded artifact source and contain 38,765 lines. acquisition.json records the URL/method; source_identity.json in each run records the match. Raw source remains Git-ignored. A different data version requires an explicitly labelled provenance audit rather than silently reusing these results.
