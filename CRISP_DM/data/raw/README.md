# Raw data provenance

The public IBM CSV was downloaded during the 2026-11-03 review and verified with SHA-256 `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`. It contains 7,043 rows and 21 source columns in the validated input. The file remains ignored by Git; the notebook retrieves it if absent or accepts `TELCO_DATA_PATH` for an explicitly recorded custom file.

Source: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

Input path, hash and official-hash match are saved per run in `artifacts/metrics/data_provenance.json`. Default cached official inputs are hash-checked as well as downloads. A local custom file is recorded honestly and still receives full schema/domain checks. Original synthetic smoke tests remain separate and are not evidence of Telco model performance. Feature timing, observation horizon, population representativeness and source-system semantics are not independently established by this static sample.
