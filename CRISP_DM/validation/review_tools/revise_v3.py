from pathlib import Path
import json
root=Path('CRISP_DM');p=root/'notebooks/01_CRISP_DM_Telco_Churn.ipynb';n=json.loads(p.read_text(encoding='utf-8'))
def get(i):return ''.join(n['cells'][i]['source'])
def put(i,s):n['cells'][i]['source']=s.splitlines(keepends=True)
def add(i,s):put(i,get(i)+'\n\n'+s)
add(1,'''### Review V3: residual risk and go/no-go register

| Residual risk | Proposed owner | Response / evidence gate |
|---|---|---|
| Feature capture/label timing unknown | Data owner + analyst | Obtain timestamped snapshots; no prospective forecast claim |
| Capacity and intervention economics unknown | Retention lead + finance | Keep F2 and top-decile policies separate; no economic approval |
| Group errors and sensitive data | Compliance + analyst | Report denominators; require agreed tolerances before any trial |
| Version incompatibility | Engineering | Matching runtime or validated regenerated bundle; stop on incompatible load |
| Population/score drift | Engineering + data owner | Review references and batch quality; do not retrain without mature labels |

Proceed with the educational local demonstration only when schema, metric recomputation and bundle tests pass. Technical metric gates remain the original AP > baseline and ROC-AUC > 0.70. Business launch remains pending consent, costs, incremental effect, owner sign-off and prospective validation; this review does not retrofit new numerical acceptance targets.''')
add(3,'''import warnings
from sklearn.exceptions import ConvergenceWarning
# Turn failed optimization into an explicit execution failure, not hidden output.
warnings.filterwarnings('error', category=ConvergenceWarning)
validated_packages=['numpy','pandas','scipy','scikit-learn','matplotlib','joblib',
                    'seaborn','streamlit','pytest','nbformat','nbclient','ipykernel','ipython']
from importlib.metadata import PackageNotFoundError
validated_versions={}
for package in validated_packages:
    try: validated_versions[package]=version(package)
    except PackageNotFoundError: pass
(ART/'metrics/requirements-validated-local.txt').write_text(
    '# Observed direct versions; Python '+platform.python_version()+'; local replay, not a Colab lock\\n'+
    '\\n'.join(f'{name}=={value}' for name,value in validated_versions.items())+'\\n',encoding='utf-8')''')
add(9,'''from IPython.display import Markdown
assert quality['missing_numeric_totals']==quality['missing_totals_at_zero_tenure']
display(Markdown(f"""**Measured audit checkpoint:** {len(raw):,} customers, {len(raw.columns)} source fields;
{quality['duplicate_ids']} duplicated IDs and {quality['duplicate_rows']} duplicate full rows.
Churn labels: {quality['class_counts']}; prevalence {raw.Churn.eq('Yes').mean():.2%}.
All {quality['missing_numeric_totals']} missing numeric totals occur at zero tenure in this file.
Spearman correlation between tenure and total charges is {corr.loc['tenure','TotalCharges']:.4f};
shared information limits interpretation of individual feature importances. These descriptive
full-sample findings do not establish feature timing, sampling representativeness or causality."""))''')
# Replace stale request to manually populate observations with actual evidence pointer.
put(10,get(10).replace('Before implementing models, record a written observation about contract/tenure and note that feature patterns may be correlated with account age.', 'The preceding measured audit checkpoint and segment table record the observations; tenure and accumulated charges share substantial rank correlation.'))
add(12,'''# Hashed membership evidence; no plaintext customer IDs exported.
split_record={name:{'n':len(values),'membership_sha256':hashlib.sha256('\\n'.join(sorted(values)).encode()).hexdigest()}
              for name,values in [('train',id_train),('validation',id_val),('test',id_test)]}
(ART/'metrics/split_integrity.json').write_text(json.dumps(split_record,indent=2),encoding='utf-8')
(ART/'metrics/feature_schema.json').write_text(json.dumps({'raw_columns':RAW_COLUMNS,'feature_columns':list(X.columns),
 'numeric_columns':num_cols,'categorical_columns':cat_cols,'learned_transforms':'fit inside training folds only'},indent=2),encoding='utf-8')''')
add(15,'''display(Markdown('**Train/CV diagnostic:** compare mean training AP with held-fold AP in the table above. '
 'A larger forest training gap can indicate overfitting; fold standard deviation is descriptive, not a confidence interval. '
 'The fixed validation AP rule, rather than training fit or this exposed test, still selects the final model. '
 'Class weights prioritize minority-label learning but scores need independent calibration validation before probability-based economics.'))''')
add(22,'''calibration_rows=pd.DataFrame({'score':test_probs,'actual':np.asarray(y_test)})
calibration_rows['bin']=pd.qcut(calibration_rows.score,q=8,duplicates='drop')
calibration_table=calibration_rows.groupby('bin',observed=True).agg(
 n=('actual','size'),positive_labels=('actual','sum'),mean_score=('score','mean'),observed_fraction=('actual','mean'))
calibration_table.to_csv(ART/'metrics/test_calibration_bins.csv')''')
add(23,'''# Fixed-prediction paired row bootstrap; no refitting, retuning or split changes.
# These percentile intervals condition on the trained pipeline and IID rows.
rng=np.random.default_rng(SEED)
bootstrap_rows=[]
y_array=np.asarray(y_test)
for _ in range(500):
    sample_index=rng.integers(0,len(y_array),len(y_array))
    truth=y_array[sample_index];prob=test_probs[sample_index]
    if len(np.unique(truth))<2:continue
    row=metrics_at(truth,prob,chosen_threshold)
    order=np.argsort(-prob,kind='stable')[:top_n]
    row['precision_at_10_percent']=float(truth[order].mean())
    row['lift_at_10_percent']=row['precision_at_10_percent']/float(truth.mean())
    bootstrap_rows.append(row)
bootstrap=pd.DataFrame(bootstrap_rows)
intervals=pd.DataFrame({'lower_95':bootstrap.quantile(.025),'upper_95':bootstrap.quantile(.975)})
intervals.to_csv(ART/'metrics/test_conditional_bootstrap_intervals.csv')
summary['conditional_bootstrap']={'resamples':len(bootstrap),'seed':SEED,
 'method':'IID paired-row percentile bootstrap, fixed pipeline and threshold; not retraining or prospective uncertainty',
 'intervals':intervals.to_dict(orient='index')}

# Subgroup support and errors: report even when positives are sparse.
def wilson_interval(successes,total):
    if total==0:return (None,None)
    z=1.959963984540054;p=successes/total;denom=1+z*z/total
    center=(p+z*z/(2*total))/denom
    half=z*np.sqrt(p*(1-p)/total+z*z/(4*total*total))/denom
    return (max(0.,float(center-half)),min(1.,float(center+half)))
for i,row in subgroup.iterrows():
    mask=X_test[row['feature']].eq(row['group']).to_numpy()
    truth=y_array[mask];flag=test_probs[mask]>=chosen_threshold
    tn,fp,fn,tp=confusion_matrix(truth,flag,labels=[0,1]).ravel()
    for key,value in zip(['tn','fp','fn','tp'],[tn,fp,fn,tp]):subgroup.loc[i,key]=int(value)
    subgroup.loc[i,'sparse_outcome_warning']=bool(min(int(truth.sum()),int((truth==0).sum()))<30)
    for metric,successes,total in [('recall',tp,tp+fn),('precision',tp,tp+fp),('false_positive_rate',fp,fp+tn)]:
        lo,hi=wilson_interval(successes,total)
        subgroup.loc[i,metric+'_lower_95']=lo
        subgroup.loc[i,metric+'_upper_95']=hi
subgroup.to_csv(ART/'metrics/subgroup_check.csv',index=False)
(ART/'metrics/summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
display(intervals.loc[['average_precision','roc_auc','precision','recall']])
display(subgroup)
print('Intervals are descriptive, conditional on this model/split, and unadjusted for multiple subgroup comparisons.')''')
add(24,'''**Uncertainty scope:** The 500 paired-row bootstrap draws use the already-fixed probabilities, recomputing top-decile rankings within each draw. They do not measure training instability, selection optimism, temporal shift or causal campaign effects. Wilson subgroup intervals are descriptive and unadjusted for multiple comparisons. Sparse positive-label support is flagged separately from total subgroup size. No test recalibration, predictor removal, threshold changes or fairness certification follow from these diagnostics.''')
put(26,get(26).replace('"model_parameters":best_model.named_steps["model"].get_params()', '"model_parameters":best_model.named_steps["model"].get_params(),"training_categories":{c:sorted(X_train[c].dropna().unique().tolist()) for c in cat_cols}'))
add(27,'''train_reference_scores=best_model.predict_proba(X_train)[:,1]
monitoring['training_score_quantiles']={str(q):float(np.quantile(train_reference_scores,q)) for q in [0,.1,.25,.5,.75,.9,1]}
monitoring['training_flag_rate']=float((train_reference_scores>=chosen_threshold).mean())
monitoring['reference_scope']='In-sample training distribution for descriptive drift monitoring, not validation performance'
monitoring['proposed_owners']={'daily_schema_and_batch_quality':'engineering','weekly_drift_review':'data owner and analyst','mature_outcomes_and_campaign':'retention lead with compliance'}
monitoring['response_rules']=['Reject invalid schema/numerics or incompatible model immediately',
 'Review unknown categories, score shifts and capacity with owners; numerical drift thresholds not yet approved',
 'Do not auto-retrain; require timestamped data, mature labels, predeclared acceptance, human approval and rollback']
(ART/'metrics/monitoring_reference.json').write_text(json.dumps(monitoring,indent=2),encoding='utf-8')''')
put(30,get(30).replace('shutil.make_archive("CRISP_DM_generated_artifacts","zip",root_dir=ART)', 'shutil.make_archive(str(ART.resolve().parent/"CRISP_DM_generated_artifacts"),"zip",root_dir=ART)'))
for c in n['cells']:
 if c['cell_type']=='code':c['execution_count']=None;c['outputs']=[]
p.write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
print('V3 notebook corrections applied.')
