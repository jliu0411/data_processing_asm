"""Validate the unchanged uploaded bundle in an isolated matching sklearn runtime."""
from pathlib import Path
import sys,json,hashlib,platform
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.review_legacy'));sys.path.insert(0,str(ROOT))
import joblib,numpy as np,pandas as pd,sklearn
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,fbeta_score,roc_auc_score,average_precision_score,brier_score_loss
from src.churn_features import add_features
from src.churn_inference import load_bundle,score_frame
assert sklearn.__version__=='1.6.1'
art=ROOT/'reports/generated_artifacts';raw=pd.read_csv(ROOT/'data/raw/Telco-Customer-Churn.csv')
bundle=load_bundle(art/'models/churn_bundle.joblib')
expected=pd.read_csv(art/'metrics/inference_demo.csv')
actual=score_frame(raw.head(3),bundle)
assert np.allclose(actual.risk_probability,expected.risk_probability,rtol=0,atol=1e-12)
_,test=train_test_split(raw,test_size=.2,stratify=raw.Churn.eq('Yes'),random_state=42)
y=test.Churn.eq('Yes');scores=score_frame(test,bundle);p=scores.risk_probability.to_numpy();flags=scores.review_flag.to_numpy()
metrics={'accuracy':accuracy_score(y,flags),'precision':precision_score(y,flags),'recall':recall_score(y,flags),
 'f1':f1_score(y,flags),'f2':fbeta_score(y,flags,beta=2),'roc_auc':roc_auc_score(y,p),
 'average_precision':average_precision_score(y,p),'brier':brier_score_loss(y,p),'positive_predictions':int(flags.sum())}
summary=json.loads((art/'metrics/summary.json').read_text())
for k,v in metrics.items():assert np.isclose(v,summary['test_metrics'][k],rtol=0,atol=1e-12),(k,v)
result={'success':True,'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__,'pandas':pd.__version__,
 'model_sha256':hashlib.sha256((art/'models/churn_bundle.joblib').read_bytes()).hexdigest(),
 'three_sample_predictions_match':True,'all_1409_test_metrics_match':True,'metrics':metrics,
 'scope':'Original upload unchanged; matching sklearn runtime only; not proof of compatibility with 1.8.0'}
(ROOT/'validation/review_runs/legacy_bundle_validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
