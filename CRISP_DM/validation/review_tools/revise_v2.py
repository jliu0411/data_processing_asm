from pathlib import Path
import json
root=Path('CRISP_DM'); p=root/'notebooks/01_CRISP_DM_Telco_Churn.ipynb'
n=json.loads(p.read_text(encoding='utf-8'))
for i,c in enumerate(n['cells']): c['id']=f'original-{i:02d}'
def source(i):return ''.join(n['cells'][i]['source'])
def setsrc(i,s):n['cells'][i]['source']=s.splitlines(keepends=True)
def append(i,s):setsrc(i,source(i)+'\n\n'+s)
append(1,'''### Review V2: decision ownership and policy boundaries

The 10% outreach capacity is a hypothetical planning constraint, not observed team capacity. Maximizing validation F2 is a research operating point, not a capacity-constrained outreach policy. Preserve both as separate diagnostics; obtain an owner-approved capacity/cost policy before real use.

| Gate | Proposed accountable role (not appointed) | Evidence needed |
|---|---|---|
| Educational technical acceptance | Project analyst | Test AP above baseline and ROC-AUC > 0.70; full reproducible pipeline |
| Queue capacity and campaign design | Retention lead | Approved contact volume, consent and treatment/control protocol |
| Cost-benefit approval | Finance | Contact cost c, incremental retention effect delta, retained margin m |
| Privacy and subgroup review | Compliance | Lawful use, access/retention rules, subgroup error tolerances |
| Release/rollback ownership | Engineering | Compatible model/runtime, validation checks, monitoring and recovery |

A symbolic campaign value is N * (delta * m - c), before fixed costs. None of delta, m or c is measured here, so no numerical ROI or economic acceptance is asserted. Technical target attainment is distinct from business readiness. Plan dependencies are input audit -> split/pipelines -> validation selection -> frozen evaluation -> local demo -> future approved pilot; duration estimates require resources not supplied in this assignment.''')
append(3,'''from importlib.metadata import version
RUNTIME = {name: version(name) for name in ['numpy','pandas','scipy','scikit-learn','matplotlib','joblib']}
RUNTIME['python'] = platform.python_version()
(ART/'metrics/runtime_versions.json').write_text(json.dumps(RUNTIME,indent=2),encoding='utf-8')''')
s=source(5)
s=s.replace('raw = pd.read_csv', '''# Hash cached as well as newly downloaded files. A custom local input is recorded,
# not falsely represented as the official source.
actual_sha = hashlib.sha256(DATA_FILE.read_bytes()).hexdigest()
if not os.getenv('TELCO_DATA_PATH') and actual_sha != EXPECTED_SHA256:
    raise ValueError(f'Cached official dataset checksum mismatch: {actual_sha}')
provenance = {'source_url': DATA_URL, 'local_path': str(DATA_FILE),
              'sha256': actual_sha, 'matches_official_sha256': actual_sha == EXPECTED_SHA256,
              'custom_input': bool(os.getenv('TELCO_DATA_PATH'))}
(ART/'metrics/data_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
raw = pd.read_csv''')
contract=(root/'src/churn_inference.py').read_text(encoding='utf-8')
contract=contract[contract.index('RAW_COLUMNS ='):contract.index('\ndef resolve_model_path')]
s+='\n\n'+contract+'''
expected_columns = set(RAW_COLUMNS) | {'customerID','Churn'}
if set(raw.columns) != expected_columns:
    raise ValueError(f'Unexpected source schema: {set(raw.columns) ^ expected_columns}')
validate_raw(raw, allow_unknown=False)
assert raw.customerID.notna().all() and raw.customerID.str.strip().ne('').all()
assert raw.Churn.notna().all() and set(raw.Churn.unique()) == {'Yes','No'}
'''
setsrc(5,s)
append(9,'''# Evidence requested by Data Understanding Review 1; descriptive only.
numeric_audit = raw[['tenure','MonthlyCharges','TotalCharges','SeniorCitizen']].apply(pd.to_numeric,errors='coerce')
numeric_audit.describe().to_csv(ART/'metrics/numeric_descriptive_statistics.csv')
corr = numeric_audit.corr(method='spearman')
corr.to_csv(ART/'metrics/numeric_spearman_correlation.csv')
fig,ax=plt.subplots(figsize=(6,5))
im=ax.imshow(corr,vmin=-1,vmax=1,cmap='coolwarm');fig.colorbar(im,ax=ax)
ax.set_xticks(range(len(corr)),corr.columns,rotation=45,ha='right')
ax.set_yticks(range(len(corr)),corr.index);ax.set_title('Numeric Spearman correlations (descriptive)')
plt.tight_layout();plt.savefig(ART/'figures/numeric_correlations.png',dpi=150);plt.show()
category_counts = pd.concat([raw[c].value_counts(dropna=False).rename_axis('value').reset_index(name='count').assign(field=c)
                            for c in raw.select_dtypes(exclude='number').columns if c!='customerID'],ignore_index=True)
category_counts.to_csv(ART/'metrics/category_value_counts.csv',index=False)
missing_total=pd.to_numeric(raw.TotalCharges,errors='coerce').isna()
pd.crosstab(raw.tenure.eq(0).rename('zero_tenure'),missing_total.rename('missing_total')).to_csv(ART/'metrics/totalcharges_missingness_context.csv')
quality={'rows':len(raw),'source_columns':len(raw.columns),'duplicate_ids':int(raw.customerID.duplicated().sum()),
         'duplicate_rows':int(raw.duplicated().sum()),'missing_numeric_totals':int(missing_total.sum()),
         'missing_totals_at_zero_tenure':int((missing_total & raw.tenure.eq(0)).sum()),
         'class_counts':raw.Churn.value_counts().to_dict()}
(ART/'metrics/data_quality_summary.json').write_text(json.dumps(quality,indent=2),encoding='utf-8')''')
append(10,'''**Review correction:** These original EDA operations inspect the full dataset, including eventual test rows. The supplied test results were also visible before this review. This limits strict holdout independence; it does not show fitted preprocessing or threshold tuning used test labels. We preserve seed 42, original partitions, candidate grids and selection rules. Reruns are frozen-design reproducibility checks, not fresh independent confirmations. Numeric correlations are descriptive and should be used to explain shared information among tenure and accumulated charges, not to redesign predictors using the exposed test.''')
s=source(15).replace('refit="ap",cv=cv,n_jobs=1)', 'refit="ap",cv=cv,n_jobs=1,error_score="raise",return_train_score=True)')
s=s.replace('i = gs.best_index_', '''pd.DataFrame(gs.cv_results_).to_csv(ART/f'metrics/cv_grid_{name}.csv',index=False)
    i = gs.best_index_''')
s=s.replace('"best_params":str(gs.best_params_)', '"cv_ap_std":float(gs.cv_results_["std_test_ap"][i]),"train_average_precision":float(gs.cv_results_["mean_train_ap"][i]),"best_params":str(gs.best_params_)')
setsrc(15,s)
setsrc(20,source(20).replace('The test results below are the unbiased held-out estimate for this specific split; uncertainty and future drift still apply.', 'The original test partition was excluded from fitted preprocessing, CV and validation selection, but full-data EDA preceded splitting and its reported results were visible before this review. Reexecution is a frozen-design replay, not a newly independent test. Uncertainty and future drift still apply.'))
append(21,'''# Row-level audit evidence deliberately excludes customer IDs and raw predictors.
pd.DataFrame({'actual_churn':np.asarray(y_test),'risk_probability':test_probs,
              'review_flag':test_probs>=chosen_threshold}).to_csv(ART/'metrics/test_predictions.csv',index=False)
cm=confusion_matrix(y_test,test_probs>=chosen_threshold,labels=[0,1])
(ART/'metrics/test_confusion_matrix.json').write_text(json.dumps({'tn':int(cm[0,0]),'fp':int(cm[0,1]),'fn':int(cm[1,0]),'tp':int(cm[1,1])},indent=2))
summary['acceptance']={'ap_exceeds_baseline':test_metrics['average_precision']>test_base['average_precision'],
                       'roc_auc_above_0_70':test_metrics['roc_auc']>.70,
                       'business_readiness':'not established', 'production_release':'not approved'}
summary['evaluation_status']='Previously exposed test; frozen-design reproducibility replay'
summary['dataset_sha256']=actual_sha
summary['runtime_versions']=RUNTIME
(ART/'metrics/summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')''')
s=source(23).replace('if len(true)<30: continue', '# Keep small groups and disclose support rather than silently omitting them.')
s=s.replace('"observed_churn":float(true.mean()),', '"positive_labels":int(true.sum()),"negative_labels":int((true==0).sum()),"predicted_positive":int((score>=chosen_threshold).sum()),"small_group_warning":len(true)<30,"observed_churn":float(true.mean()),')
setsrc(23,s)
append(24,'''**Review limitation:** Earlier full-dataset EDA and prior exposure to test results prevent a claim of pristine holdout independence. We did not change model candidates, fitted-transform policy, seed, split, scoring metric or threshold rule in response. Additional test diagnostics are descriptive; they are not used for model acceptance tuning or threshold optimization.''')
s=source(26).replace('"created_utc":datetime.now(timezone.utc).isoformat()', '"created_utc":datetime.now(timezone.utc).isoformat(),"runtime_versions":RUNTIME,"dataset_sha256":actual_sha,"model_parameters":best_model.get_params(deep=False)["model"].get_params()')
setsrc(26,s)
append(27,'''monitoring['training_categories']={c:sorted(X_train[c].dropna().unique().tolist()) for c in cat_cols}
monitoring['train_numeric_missing_rates']=X_train[num_cols].isna().mean().to_dict()
monitoring['runtime_versions']=RUNTIME
(ART/'metrics/monitoring_reference.json').write_text(json.dumps(monitoring,indent=2),encoding='utf-8')''')
append(28,'''**Review status:** Two Codex review rounds are recorded separately for each phase under `reviews/Phase_*`. These are same-session AI review records, not independent Claude/GPT-5 sessions. Automated local execution is documented under `validation/review_runs/`; no student manual checklist is marked complete by the agent. Google Colab-specific execution remains a separate verification task.''')
for c in n['cells']:
 if c['cell_type']=='code':c['execution_count']=None;c['outputs']=[]
p.write_text(json.dumps(n,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
print('V2 notebook changes applied.')
