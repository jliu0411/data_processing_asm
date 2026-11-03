"""Trusted local bundle inference; PCA inputs must already exist."""
from pathlib import Path
import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import InconsistentVersionWarning
from src.fraud_utils import MODEL_COLS,validate_data

def load_bundle(path=None):
 path=Path(path) if path else Path(__file__).resolve().parents[1]/'artifacts/models/fraud_bundle.joblib'
 try:
  with warnings.catch_warnings():
   warnings.simplefilter('error',InconsistentVersionWarning)
   return joblib.load(path)
 except InconsistentVersionWarning as err:
  raise ValueError(f'Model requires matching sklearn {err.original_sklearn_version}; do not patch pickle internals') from err

def score_frame(frame,bundle):
 validate_data(frame,require_target=False)
 if list(bundle['model_columns'])!=MODEL_COLS:raise ValueError('Unsupported bundle feature schema')
 threshold=bundle['threshold']
 if not np.isscalar(threshold) or not np.isfinite(threshold) or not 0<=threshold<=1:raise ValueError('Invalid threshold')
 model=bundle['pipeline']
 if list(model.classes_)!=[0,1]:raise ValueError('Binary classes must be [0,1]')
 probs=np.asarray(model.predict_proba(frame[MODEL_COLS]))
 if probs.shape!=(len(frame),2) or not np.isfinite(probs).all() or not ((probs>=0)&(probs<=1)).all() or not np.allclose(probs.sum(axis=1),1):
  raise ValueError('Invalid probability output')
 return pd.DataFrame({'fraud_risk':probs[:,1],'flagged_for_review':probs[:,1]>=threshold})
