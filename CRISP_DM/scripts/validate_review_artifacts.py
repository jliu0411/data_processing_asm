"""Recompute saved evaluation metrics and exercise actual trusted model bundles."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import warnings

import joblib
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import (accuracy_score,precision_score,recall_score,f1_score,
 fbeta_score,roc_auc_score,average_precision_score,brier_score_loss,confusion_matrix)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.churn_inference import load_bundle,score_frame

parser=argparse.ArgumentParser();parser.add_argument('--stage',required=True,choices=['V2','V3']);args=parser.parse_args()
run=ROOT/'validation/review_runs'/args.stage;art=run/'artifacts'
summary=json.loads((art/'metrics/summary.json').read_text())
pred=pd.read_csv(art/'metrics/test_predictions.csv');y=pred.actual_churn;p=pred.risk_probability
flag=p>=summary['selected_threshold']
expected={'accuracy':accuracy_score(y,flag),'precision':precision_score(y,flag),'recall':recall_score(y,flag),
 'f1':f1_score(y,flag),'f2':fbeta_score(y,flag,beta=2),'roc_auc':roc_auc_score(y,p),
 'average_precision':average_precision_score(y,p),'brier':brier_score_loss(y,p),'positive_predictions':int(flag.sum())}
for key,value in expected.items():assert np.isclose(value,summary['test_metrics'][key],rtol=0,atol=1e-12),(key,value)
assert len(pred)==summary['n_test']
assert np.array_equal(flag,pred.review_flag)
assert pred.columns.tolist()==['actual_churn','risk_probability','review_flag']
n=summary['top_decile']['top_10_percent_count'];top=np.argsort(-p.to_numpy(),kind='stable')[:n]
assert np.isclose(y.iloc[top].mean(),summary['top_decile']['precision_at_10_percent'])
raw=pd.read_csv(ROOT/'data/raw/Telco-Customer-Churn.csv')
checks={};warnings_seen={}
for name,model in [('replayed',art/'models/churn_bundle.joblib'),('uploaded',ROOT/'reports/generated_artifacts/models/churn_bundle.joblib')]:
 with warnings.catch_warnings(record=True) as seen:
  warnings.simplefilter('always')
  try:
   bundle=joblib.load(model);out=score_frame(raw.head(25),bundle)
  except Exception as error:
   if name!='uploaded':raise
   checks[name]={'load_and_score':False,'error':f'{type(error).__name__}: {error}'}
   warnings_seen[name]=[str(w.message) for w in seen]
   continue
  warnings_seen[name]=[str(w.message) for w in seen]
 assert len(out)==25 and out.columns.tolist()==['risk_probability','review_flag']
 direct=bundle['pipeline'].predict_proba(__import__('src.churn_features',fromlist=['add_features']).add_features(raw.head(25)).reindex(columns=bundle['feature_columns']))[:,1]
 assert np.allclose(out.risk_probability,direct,rtol=0,atol=1e-12)
 for column,value in [('TotalCharges','not numeric'),('MonthlyCharges',np.inf),('SeniorCitizen',7)]:
  invalid=raw.head(2).copy();invalid[column]=value
  try:score_frame(invalid,bundle)
  except ValueError:pass
  else:raise AssertionError('Invalid input accepted')
 unknown=raw.head(2).copy();unknown['Contract']='UNSEEN_CONTRACT'
 assert np.isfinite(score_frame(unknown,bundle).risk_probability).all()
 checks[name]={'load_and_score':True,'numeric_rejection':True,'unknown_category':True,'direct_prediction_equivalence':True,'sha256':hashlib.sha256(model.read_bytes()).hexdigest()}
input_path=run/'batch_input.csv';raw.head(5).to_csv(input_path,index=False)
result=subprocess.run([sys.executable,str(ROOT/'scripts/predict_batch.py'),'--input',str(input_path),'--output',str(run/'batch_scores.csv'),'--model',str(art/'models/churn_bundle.joblib')],capture_output=True,text=True,cwd=ROOT.parent)
assert result.returncode==0,result.stderr
assert len(pd.read_csv(run/'batch_scores.csv'))==5
figures=[]
for path in (art/'figures').glob('*.png'):
 with Image.open(path) as im:im.verify()
 figures.append(path.name)
uploaded=json.loads((ROOT/'reports/generated_artifacts/metrics/summary.json').read_text())
delta={key:float(summary['test_metrics'][key])-float(value) for key,value in uploaded['test_metrics'].items()}
report={'stage':args.stage,'metrics_recomputed':True,'confusion_matrix':confusion_matrix(y,flag).tolist(),
 'all_metric_deltas_vs_uploaded':delta,'bundle_checks':checks,'warnings':warnings_seen,
 'cli_passed':True,'figure_files_verified':figures,'test_exposure':'Reproducibility replay; not fresh evaluation'}
(run/'artifact_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
