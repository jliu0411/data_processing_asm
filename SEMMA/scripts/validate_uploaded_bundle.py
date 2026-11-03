"""Validate preserved V1 upload in an isolated matching sklearn environment."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.review_legacy'));sys.path.insert(0,str(ROOT))
import numpy as np,pandas as pd,sklearn
from src.fraud_utils import classification_metrics,review_at_capacity
from src.fraud_inference import load_bundle,score_frame
assert sklearn.__version__=='1.6.1'
art=ROOT/'reports/generated_artifacts';expected=json.loads((art/'metrics/summary.json').read_text())
raw=pd.read_csv(ROOT/'data/raw/creditcard.csv').sort_values('Time',kind='stable').reset_index(drop=True)
test=raw.iloc[int(.6*len(raw))+int(.2*len(raw)):]
bundle=load_bundle(art/'models/fraud_bundle.joblib');out=score_frame(test,bundle)
measured=classification_metrics(test.Class.to_numpy(),out.fraud_risk.to_numpy(),expected['selected_validation_f2_threshold'])
for key,value in measured.items():
 key='flagged_fraction' if key=='flagged_rate' else key
 assert np.isclose(value,expected['test_metrics'][key],rtol=0,atol=1e-12),(key,value)
for item in expected['test_capacity']:
 actual=review_at_capacity(test.Class.to_numpy(),out.fraud_risk.to_numpy(),item['review_fraction'])
 for key in ['reviewed','fraud_found','precision_at_k','recall_at_k']:assert np.isclose(actual[key],item[key])
result={'success':True,'timestamp_utc':datetime.now(timezone.utc).isoformat(),'sklearn':sklearn.__version__,
 'all_historical_test_metrics_match':True,'historical_top_k_results_match':True,'test_rows':len(test),
 'model_sha256':hashlib.sha256((art/'models/fraud_bundle.joblib').read_bytes()).hexdigest(),
 'scope':'Unchanged original uploaded model; V1 row-count split; separate from corrected V3 outputs'}
(ROOT/'validation/review_runs/uploaded_bundle_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
