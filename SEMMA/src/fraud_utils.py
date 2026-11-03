"""Validated SEMMA schema, fold-contained preprocessing and reporting helpers."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, FunctionTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
 f1_score, fbeta_score, precision_score, recall_score, roc_auc_score)
PCA_COLS=[f'V{i}' for i in range(1,29)]
MODEL_COLS=PCA_COLS+['Amount']
DATA_COLS=['Time']+PCA_COLS+['Amount','Class']

def validate_data(frame, require_target=True):
    if not isinstance(frame,pd.DataFrame) or frame.empty:
        raise ValueError('Nonempty input table required')
    if not frame.columns.is_unique:
        raise ValueError('Duplicate columns are not permitted')
    expected=DATA_COLS if require_target else MODEL_COLS
    missing=[name for name in expected if name not in frame]
    if missing:raise ValueError(f'Missing required columns: {missing}')
    if not all(pd.api.types.is_numeric_dtype(frame[name]) for name in expected):
        raise ValueError('Non-numeric required column')
    if not np.isfinite(frame[expected].to_numpy(dtype=float)).all():
        raise ValueError('Non-finite values in required columns')
    if frame.Amount.lt(0).any():raise ValueError('Amount must be non-negative')
    if require_target:
        if frame.Time.lt(0).any():raise ValueError('Time must be non-negative')
        if not frame.Class.isin([0,1]).all():raise ValueError('Class labels must be 0 or 1')

def validated_scores(y, prob):
    y=np.asarray(y);prob=np.asarray(prob)
    if y.ndim!=1 or prob.ndim!=1 or len(y)==0 or len(y)!=len(prob):
        raise ValueError('Invalid label or probability dimensions/lengths')
    if not np.issubdtype(y.dtype,np.number) or not np.issubdtype(prob.dtype,np.number):
        raise ValueError('Numeric labels and probabilities required')
    if not np.isfinite(y).all() or not np.isin(y,[0,1]).all():
        raise ValueError('Labels must be finite binary 0/1 values')
    if not np.isfinite(prob).all() or not ((prob>=0)&(prob<=1)).all():
        raise ValueError('Probabilities must be finite and in [0,1]')
    return y.astype(int),prob.astype(float)

def classification_metrics(y, prob, threshold):
    y,prob=validated_scores(y,prob)
    if not np.isscalar(threshold) or not np.isfinite(threshold) or not 0<=threshold<=1:
        raise ValueError('Invalid threshold')
    pred=prob>=threshold
    return {'accuracy':float(accuracy_score(y,pred)),
      'precision':float(precision_score(y,pred,zero_division=0)),
      'recall':float(recall_score(y,pred,zero_division=0)),
      'f1':float(f1_score(y,pred,zero_division=0)),
      'f2':float(fbeta_score(y,pred,beta=2,zero_division=0)),
      'average_precision':float(average_precision_score(y,prob)) if y.sum() else 0.0,
      'brier':float(brier_score_loss(y,prob)),
      'flagged_count':int(pred.sum()),'flagged_rate':float(pred.mean()),
      'roc_auc':float(roc_auc_score(y,prob)) if len(np.unique(y))==2 else None}

def review_at_capacity(y, prob, capacity_fraction=.005):
    y,prob=validated_scores(y,prob)
    if not np.isscalar(capacity_fraction) or not np.isfinite(capacity_fraction) or not 0<capacity_fraction<=1:
        raise ValueError('capacity_fraction must be in (0,1]')
    k=max(1,math.ceil(len(y)*capacity_fraction));indices=np.argsort(-prob,kind='stable')[:k]
    tp=int(y[indices].sum());prevalence=float(y.mean())
    return {'fraction':float(capacity_fraction),'reviewed':k,'fraud_found':tp,'precision_at_k':tp/k,
      'recall_at_k':tp/int(y.sum()) if y.sum() else 0.0,'lift_at_k':tp/k/prevalence if prevalence else None}


def chronological_partitions(frame):
    """Approximate 60/20/20 cuts; timestamp ties belong to the earlier partition."""
    if frame.empty or not np.isfinite(frame['Time']).all() or frame['Time'].lt(0).any():
        raise ValueError('Nonempty finite nonnegative Time required')
    ordered = frame.sort_values('Time', kind='stable').reset_index(drop=True)
    times = ordered.Time.to_numpy()
    first = int(np.searchsorted(times, times[int(.6*len(times))-1], side='right'))
    second = int(np.searchsorted(times, times[int(.8*len(times))-1], side='right'))
    if not 0 < first < second < len(ordered):
        raise ValueError('Insufficient distinct timestamps for three chronological partitions')
    train, validation, test = ordered.iloc[:first].copy(), ordered.iloc[first:second].copy(), ordered.iloc[second:].copy()
    assert train.Time.max() < validation.Time.min() and validation.Time.max() < test.Time.min()
    return ordered, train, validation, test

def make_preprocessor():
    return ColumnTransformer([
        ('pca',Pipeline([
            ('impute',SimpleImputer(strategy='median')),
            ('scale',StandardScaler())]),PCA_COLS),
        ('amount',Pipeline([
            ('impute',SimpleImputer(strategy='median')),
            ('log',FunctionTransformer(np.log1p,feature_names_out='one-to-one')),
            ('scale',StandardScaler())]),['Amount']),
    ],remainder='drop')

def pipeline_for(estimator):
    return Pipeline([('prep',make_preprocessor()),('model',clone(estimator))])



def temporal_folds(times, n_splits=2):
    """Expanding folds over unique timestamp groups, never across ties."""
    from sklearn.model_selection import TimeSeriesSplit
    times=np.asarray(times)
    if times.ndim!=1 or len(times)==0 or not np.isfinite(times).all() or np.any(np.diff(times)<0):
        raise ValueError('Sorted finite one-dimensional timestamps required')
    unique=np.unique(times)
    for past,future in TimeSeriesSplit(n_splits=n_splits).split(unique):
        tr=np.flatnonzero(times<=unique[past[-1]])
        va=np.flatnonzero((times>=unique[future[0]])&(times<=unique[future[-1]]))
        assert times[tr].max()<times[va].min()
        yield tr,va
