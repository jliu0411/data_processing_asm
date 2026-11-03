import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.churn_features import add_features, SERVICE_COLS

def row(tenure=0,total=" "):
    out={'tenure':tenure,'TotalCharges':total,'MonthlyCharges':65.1,'SeniorCitizen':0}
    out.update({name:'No' for name in SERVICE_COLS});out['OnlineSecurity']='Yes';return out

def test_zero_tenure_blank_totalbecomes_zero():
    df=add_features(pd.DataFrame([row()]))
    assert df.TotalCharges.iloc[0]==0
    assert df.ActiveServiceCount.iloc[0]==1

def test_unknown_totalcharges_remains_nan_for_nonzero_tenure():
    df=add_features(pd.DataFrame([row(tenure=7,total='  ')]))
    assert pd.isna(df.TotalCharges.iloc[0])

def test_feature_function_does_not_mutate_input():
    raw=pd.DataFrame([row(tenure=3,total='150.5')])
    _=add_features(raw)
    assert raw['TotalCharges'].iloc[0]=='150.5'
