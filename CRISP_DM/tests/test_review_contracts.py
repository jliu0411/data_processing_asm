import ast
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.churn_features import add_features
from src.churn_inference import validate_raw, score_frame, RAW_COLUMNS, CATEGORY_LEVELS


def fixture_row():
 row={name:levels[0] for name,levels in CATEGORY_LEVELS.items()}
 row.update(tenure=2,MonthlyCharges=40,TotalCharges='80',SeniorCitizen=0)
 return row


def test_notebook_features_match_shared_source():
 notebook=json.loads((ROOT/'notebooks/01_CRISP_DM_Telco_Churn.ipynb').read_text(encoding='utf-8'))
 cell=next(c for c in notebook['cells'] if c.get('id')=='original-12')
 node=next(x for x in ast.parse(''.join(cell['source'])).body if isinstance(x,ast.FunctionDef) and x.name=='add_features')
 source=ast.parse((ROOT/'src/churn_features.py').read_text())
 expected=next(x for x in source.body if isinstance(x,ast.FunctionDef) and x.name=='add_features')
 assert ast.dump(node)==ast.dump(expected)


def test_training_imputer_and_scaler_ignore_validation_values():
 notebook=json.loads((ROOT/'notebooks/01_CRISP_DM_Telco_Churn.ipynb').read_text(encoding='utf-8'))
 cell=next(c for c in notebook['cells'] if c.get('id')=='original-13')
 scope=dict(ColumnTransformer=ColumnTransformer,Pipeline=Pipeline,SimpleImputer=SimpleImputer,
            StandardScaler=StandardScaler,OneHotEncoder=OneHotEncoder,num_cols=['value'],cat_cols=['category'])
 exec(''.join(cell['source']),scope)
 pre=scope['preprocess']
 pre.fit(pd.DataFrame({'value':[1.,3.,np.nan],'category':['A','B','A']}))
 before=pre.named_transformers_['num']['impute'].statistics_.copy()
 transformed=pre.transform(pd.DataFrame({'value':[1e9,np.nan],'category':['UNSEEN','A']}))
 assert np.allclose(before,[2.])
 assert np.allclose(pre.named_transformers_['num']['scale'].mean_,[2.])
 assert np.allclose(before,pre.named_transformers_['num']['impute'].statistics_)
 assert np.isfinite(transformed).all()


@pytest.mark.parametrize('field,value',[('TotalCharges','garbage'),('tenure',-1),('MonthlyCharges',np.inf),('SeniorCitizen',2),('tenure',1.5)])
def test_invalid_values_rejected(field,value):
 row=fixture_row();row[field]=value
 with pytest.raises(ValueError):validate_raw(pd.DataFrame([row]))


def test_input_selection_unknowns_and_missing_totals():
 row=fixture_row();row.update(customerID='private',Churn='Yes',TotalCharges=' ',Contract='new category')
 raw=validate_raw(pd.DataFrame([row]))
 assert set(raw.columns)==set(RAW_COLUMNS)
 assert pd.isna(add_features(raw).TotalCharges.iloc[0])
 with pytest.raises(ValueError,match='unexpected categories'):validate_raw(pd.DataFrame([row]),allow_unknown=False)


def test_empty_missing_duplicate_schema_rejected():
 with pytest.raises(ValueError):validate_raw(pd.DataFrame())
 with pytest.raises(ValueError):validate_raw(pd.DataFrame([fixture_row()]).drop(columns='tenure'))
 frame=pd.DataFrame([fixture_row()]); frame=pd.concat([frame,frame[['tenure']]],axis=1)
 with pytest.raises(ValueError,match='Duplicate'):validate_raw(frame)

def test_notebook_validator_matches_shared_source():
 notebook=json.loads((ROOT/'notebooks/01_CRISP_DM_Telco_Churn.ipynb').read_text(encoding='utf-8'))
 cell=next(c for c in notebook['cells'] if c.get('id')=='original-05')
 actual=next(x for x in ast.parse(''.join(cell['source'])).body if isinstance(x,ast.FunctionDef) and x.name=='validate_raw')
 expected=next(x for x in ast.parse((ROOT/'src/churn_inference.py').read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='validate_raw')
 assert ast.dump(actual)==ast.dump(expected)


class FakePipeline:
 classes_=np.array([0,1])
 def predict_proba(self,frame):return np.tile([.4,.6],(len(frame),1))


def fake_bundle():
 return {'raw_columns':RAW_COLUMNS,'feature_columns':list(add_features(pd.DataFrame([fixture_row()])).columns),
         'pipeline':FakePipeline(),'threshold':.3}


@pytest.mark.parametrize('threshold',[np.nan,-.1,1.1])
def test_invalid_bundle_threshold(threshold):
 bundle=fake_bundle();bundle['threshold']=threshold
 with pytest.raises(ValueError,match='threshold'):score_frame(pd.DataFrame([fixture_row()]),bundle)


def test_wrong_class_order_and_probability_rejected():
 bundle=fake_bundle();bundle['pipeline'].classes_=np.array([1,0])
 with pytest.raises(ValueError,match='classes'):score_frame(pd.DataFrame([fixture_row()]),bundle)
 bundle=fake_bundle();bundle['pipeline'].predict_proba=lambda frame:np.tile([0,np.nan],(len(frame),1))
 with pytest.raises(ValueError,match='probability'):score_frame(pd.DataFrame([fixture_row()]),bundle)


def test_bundle_schema_and_unknown_diagnostics():
 from src.churn_inference import input_diagnostics
 bundle=fake_bundle();bundle['feature_columns']=bundle['feature_columns'][:-1]
 with pytest.raises(ValueError,match='schema'):score_frame(pd.DataFrame([fixture_row()]),bundle)
 row=fixture_row();row['Contract']='NEW'
 diagnostic=input_diagnostics(pd.DataFrame([row]),fake_bundle())
 assert diagnostic['unknown_category_fractions']['Contract']==1.
