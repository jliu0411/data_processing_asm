"""Synthetic DATA ONLY for notebook smoke testing. Never use for empirical conclusions."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def generate(n=720, seed=42):
    rng=np.random.default_rng(seed)
    tenure=rng.integers(0,73,n)
    contract=rng.choice(['Month-to-month','One year','Two year'],n,p=[.55,.25,.20])
    internet=rng.choice(['DSL','Fiber optic','No'],n,p=[.4,.44,.16])
    payment=rng.choice(['Electronic check','Mailed check','Bank transfer (automatic)','Credit card (automatic)'],n)
    data={'customerID':[f'SYNTH-{i:06d}' for i in range(n)],
      'gender':rng.choice(['Male','Female'],n),
      'SeniorCitizen':rng.choice([0,1],n,p=[.82,.18]),
      'Partner':rng.choice(['Yes','No'],n), 'Dependents':rng.choice(['Yes','No'],n),
      'tenure':tenure,'PhoneService':rng.choice(['Yes','No'],n,p=[.89,.11]),
      'MultipleLines':rng.choice(['Yes','No','No phone service'],n),
      'InternetService':internet}
    for c in ['OnlineSecurity','OnlineBackup','DeviceProtection','TechSupport','StreamingTV','StreamingMovies']:
        data[c]=rng.choice(['Yes','No','No internet service'],n)
    data['Contract']=contract;data['PaperlessBilling']=rng.choice(['Yes','No'],n)
    data['PaymentMethod']=payment
    data['MonthlyCharges']=np.round(rng.uniform(18,110,n),2)
    totals=np.round(tenure*data['MonthlyCharges']*rng.uniform(.9,1.05,n),2).astype(object)
    totals[tenure==0]=' '
    data['TotalCharges']=totals
    logit=-1.5+1.25*(contract=='Month-to-month')+.85*(internet=='Fiber optic')-.03*tenure+.006*data['MonthlyCharges']
    prob=1/(1+np.exp(-logit))
    data['Churn']=np.where(rng.random(n)<prob,'Yes','No')
    return pd.DataFrame(data)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--rows',type=int,default=720);a=p.parse_args()
    path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
    df=generate(a.rows);df.to_csv(path,index=False)
    print('Synthetic fixture ONLY:',path,'rows',len(df))
