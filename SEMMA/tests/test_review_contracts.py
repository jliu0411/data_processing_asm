import ast,json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from src.fraud_utils import (MODEL_COLS,PCA_COLS,validate_data,classification_metrics,review_at_capacity,make_preprocessor)
ROOT=Path(__file__).resolve().parents[1]

@pytest.mark.parametrize('labels,scores',[
 ([0,.5],[.1,.2]),([0,2],[.1,.2]),([0,np.nan],[.1,.2]),
 ([0,1],[.1,np.inf]),([0,1],[.1,-.1]),([0,1],[.1,np.nan]),([[0,1]],[.1,.2])])
def test_invalid_scoring_inputs_rejected(labels,scores):
 for fn in [lambda:classification_metrics(labels,scores,.5),lambda:review_at_capacity(labels,scores,.5)]:
  with pytest.raises(ValueError):fn()

def test_empty_and_duplicate_schema_rejected():
 with pytest.raises(ValueError):validate_data(pd.DataFrame(columns=MODEL_COLS),False)
 data=pd.DataFrame({c:[0.] for c in MODEL_COLS})
 with pytest.raises(ValueError):validate_data(pd.concat([data,data[['Amount']]],axis=1),False)

def test_actual_preprocessor_training_statistics_and_exclusions():
 training=pd.DataFrame({c:[1.,3.,np.nan] for c in MODEL_COLS})
 training['Class']=[0,0,1];training['Time']=[0,1,2]
 prep=make_preprocessor().fit(training)
 med=prep.named_transformers_['pca']['impute'].statistics_.copy()
 assert np.allclose(med,2.)
 future=pd.DataFrame({c:[1e8,np.nan] for c in MODEL_COLS});future['Class']=[1,1];future['Time']=[1e15,1e15]
 result=prep.transform(future)
 assert result.shape==(2,29) and np.isfinite(result).all()
 assert np.allclose(prep.named_transformers_['pca']['impute'].statistics_,med)
 assert np.allclose(prep.named_transformers_['pca']['scale'].mean_,2.)

def test_preprocessing_source_notebook_parity():
 book=json.loads((ROOT/'notebooks/01_SEMMA_Credit_Card_Fraud.ipynb').read_text(encoding='utf-8'))
 code=ast.parse(''.join(book['cells'][9]['source']))
 shared=ast.parse((ROOT/'src/fraud_utils.py').read_text(encoding='utf-8'))
 for name in ['make_preprocessor','pipeline_for']:
  actual=next(n for n in code.body if isinstance(n,ast.FunctionDef) and n.name==name)
  expected=next(n for n in shared.body if isinstance(n,ast.FunctionDef) and n.name==name)
  assert ast.dump(actual)==ast.dump(expected)


def test_source_notebook_validator_parity():
 book=json.loads((ROOT/'notebooks/01_SEMMA_Credit_Card_Fraud.ipynb').read_text(encoding='utf-8'))
 actual=next(n for n in ast.parse(''.join(book['cells'][3]['source'])).body if isinstance(n,ast.FunctionDef) and n.name=='validate_data')
 expected=next(n for n in ast.parse((ROOT/'src/fraud_utils.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='validate_data')
 assert ast.dump(actual)==ast.dump(expected)

class FakeModel:
 classes_=np.array([0,1])
 def predict_proba(self,frame):return np.tile([.2,.8],(len(frame),1))

def bundle():return {'model_columns':MODEL_COLS,'threshold':.5,'pipeline':FakeModel()}
def data():return pd.DataFrame({name:[1.,2.] for name in MODEL_COLS})

@pytest.mark.parametrize('threshold',[np.nan,-.1,1.1])
def test_invalid_bundle_threshold(threshold):
 from src.fraud_inference import score_frame
 b=bundle();b['threshold']=threshold
 with pytest.raises(ValueError):score_frame(data(),b)

def test_bundle_classes_schema_and_output():
 from src.fraud_inference import score_frame
 b=bundle();b['pipeline'].classes_=np.array([1,0])
 with pytest.raises(ValueError):score_frame(data(),b)
 b=bundle();b['model_columns']=MODEL_COLS[:-1]
 with pytest.raises(ValueError):score_frame(data(),b)
 b=bundle();b['pipeline'].predict_proba=lambda frame:np.array([[.1,np.nan],[.2,.8]])
 with pytest.raises(ValueError):score_frame(data(),b)

def test_scoring_exports_only_scores_even_with_extra_label_or_ids():
 from src.fraud_inference import score_frame
 frame=data();frame['Class']=[1,0];frame['Time']=[0,1];frame['private_id']=['a','b']
 result=score_frame(frame,bundle())
 assert result.columns.tolist()==['fraud_risk','flagged_for_review'] and len(result)==len(frame)


def test_temporal_folds_do_not_split_equal_timestamps():
 from src.fraud_utils import temporal_folds
 times=np.repeat(np.arange(12),[1,4,2,1,5,1,3,1,6,1,2,1])
 folds=list(temporal_folds(times))
 assert len(folds)==2 and len(folds[0][0])<len(folds[1][0])
 for tr,va in folds:
  assert times[tr].max()<times[va].min()
  assert not set(times[tr])&set(times[va])

def test_unsorted_temporal_folds_rejected():
 from src.fraud_utils import temporal_folds
 with pytest.raises(ValueError):list(temporal_folds(np.array([0,2,1,3])))


def test_temporal_fold_notebook_source_parity():
 book=json.loads((ROOT/'notebooks/01_SEMMA_Credit_Card_Fraud.ipynb').read_text(encoding='utf-8'))
 actual=next(n for n in ast.parse(''.join(book['cells'][11]['source'])).body if isinstance(n,ast.FunctionDef) and n.name=='temporal_folds')
 expected=next(n for n in ast.parse((ROOT/'src/fraud_utils.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='temporal_folds')
 assert ast.dump(actual)==ast.dump(expected)

def test_single_timestamp_cannot_form_three_periods():
 from src.fraud_utils import chronological_partitions
 with pytest.raises(ValueError):chronological_partitions(pd.DataFrame({'Time':[1.]*10}))

def test_zero_positive_capacity_has_no_undefined_numeric_lift():
 result=review_at_capacity([0,0],[.2,.8],.5)
 assert result['lift_at_k'] is None and result['recall_at_k']==0


def test_notebook_scoring_helpers_match_shared_validated_source():
 book=json.loads((ROOT/'notebooks/01_SEMMA_Credit_Card_Fraud.ipynb').read_text(encoding='utf-8'))
 actual=ast.parse(''.join(book['cells'][15]['source']))
 shared=ast.parse((ROOT/'src/fraud_utils.py').read_text(encoding='utf-8'))
 for name in ['validated_scores','classification_metrics','review_at_capacity']:
  a=next(n for n in actual.body if isinstance(n,ast.FunctionDef) and n.name==name)
  b=next(n for n in shared.body if isinstance(n,ast.FunctionDef) and n.name==name)
  assert ast.dump(a)==ast.dump(b)
