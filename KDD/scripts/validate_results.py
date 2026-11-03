"""Verify saved real KDD results and prototype independently, without mining anew."""
import argparse,json,hashlib,subprocess,sys
from pathlib import Path
import numpy as np,pandas as pd
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.kdd_utils import clean_groceries,build_baskets,chronological_split,hide_one_per_basket
from src.rule_bundle import load_bundle,suggest
parser=argparse.ArgumentParser();parser.add_argument('--stage',required=True);args=parser.parse_args()
run=ROOT/'validation/review_runs'/args.stage;art=run/'artifacts';summary=json.loads((art/'metrics/summary.json').read_text())
raw=pd.read_csv(ROOT/'data/raw/Groceries_dataset.csv',dtype={'Member_number':'string'})
assert len(raw)==38765 and hashlib.sha256((ROOT/'data/raw/Groceries_dataset.csv').read_bytes()).hexdigest()==summary['source_sha256']
clean,audit=clean_groceries(raw);baskets=build_baskets(clean);train,val,test=chronological_split(baskets)
assert [len(train),len(val),len(test)]==[9399,2771,2793]
assert train.Date.max()<val.Date.min() and val.Date.max()<test.Date.min()
transactions=[set(x) for x in train['items']]
frequent=pd.read_csv(art/'metrics/frequent_itemsets.csv');rule_table=pd.read_csv(art/'metrics/association_rules.csv')
for row in frequent.itertuples():
 items=set(json.loads(row.items_json));count=sum(items<=basket for basket in transactions)
 assert count==row.count and np.isclose(count/len(train),row.support,atol=1e-12)
for row in rule_table.itertuples():
 lhs=set(json.loads(row.antecedent_items_json));rhs=set(json.loads(row.consequent_items_json))
 joint=sum(lhs|rhs<=x for x in transactions);left=sum(lhs<=x for x in transactions);right=sum(rhs<=x for x in transactions);n=len(train)
 assert joint==row.joint_count and left==row.antecedent_count
 for actual,expected in [(joint/n,row.support),(joint/left,row.confidence),(joint*n/(left*right),row.lift),(joint/n-left*right/n**2,row.leverage)]:assert np.isclose(actual,expected,atol=1e-12,rtol=0)
cases=pd.read_csv(art/'metrics/test_completion_cases.csv');examples=hide_one_per_basket(test,43)
assert len(cases)==len(examples)==2757
bundle=load_bundle(art/'models/kdd_rule_bundle.json')
for row,(observed,hidden) in zip(cases.itertuples(),examples):
 assert hidden==row.hidden_item and observed==frozenset(json.loads(row.observed_items_json)) and hidden not in observed
 baseline=[x for x in bundle['popular_items'] if x not in observed][:3]
 rules=suggest(observed,bundle,3,False);hybrid=suggest(observed,bundle,3,True)
 for recs,saved,flag in [(baseline,row.popularity_recommendations_json,row.popularity_hit),(rules,row.rule_recommendations_json,row.rule_hit),(hybrid,row.hybrid_recommendations_json,row.hybrid_hit)]:
  assert recs==json.loads(saved) and (hidden in recs)==flag
 assert bool(rules)==row.rule_applied
policies=[('Popularity top-3 baseline','popularity_hit',False),('Apriori rules only','rule_hit',True),('Apriori rules + popularity fallback','hybrid_hit',True)]
for name,column,uses_rules in policies:
 expected=summary['heldout_policy_metrics'][name]
 assert expected['n_evaluable_baskets']==len(cases)
 assert np.isclose(cases[column].mean(),expected['hit_at_3'],rtol=0,atol=1e-12)
 assert np.isclose(cases.rule_applied.mean() if uses_rules else 0.,expected['rule_coverage'],rtol=0,atol=1e-12)
freeze=json.loads((ROOT/'validation/review_runs/Phase_04_V3/artifacts/metrics/selection_frozen.json').read_text())
assert summary['frozen_thresholds']==freeze['thresholds']
assert bundle['selection_freeze']['rules_sha256']==freeze['rules_sha256']
assert hashlib.sha256(json.dumps(bundle['rules'],sort_keys=True,allow_nan=False).encode()).hexdigest()==freeze['rules_sha256']
result=subprocess.run([sys.executable,str(ROOT/'scripts/recommend.py'),'--model',str(art/'models/kdd_rule_bundle.json'),'--basket','fruit/vegetable juice','--rules-only'],capture_output=True,text=True,cwd=ROOT.parent)
assert result.returncode==0,result.stderr
assert json.loads(result.stdout)['suggested_items']==['rolls/buns']
assert suggest(['NEVER_SEEN'],bundle,3,False)==[]
assert len(suggest(['NEVER_SEEN'],bundle,3,True))==3
figures=[]
for path in (art/'figures').glob('*.png'):
 with Image.open(path) as im:im.verify()
 figures.append(path.name)
original=json.loads((ROOT/'reports/generated_artifacts/metrics/summary.json').read_text())
assert summary['dataset_counts']==original['dataset_counts'] and summary['frozen_thresholds']==original['frozen_thresholds']
assert summary['heldout_policy_metrics']==original['heldout_policy_metrics']
report={'success':True,'source_hash_matches_original':True,'all_itemsets_verified_by_direct_counts':len(frequent),
 'all_directional_rule_metrics_verified':len(rule_table),'all_masks_recommendations_and_hits_verified':len(cases),
 'popularity_hits':int(cases.popularity_hit.sum()),'rule_only_hits':int(cases.rule_hit.sum()),'hybrid_hits':int(cases.hybrid_hit.sum()),
 'covered_baskets':int(cases.rule_applied.sum()),'exact_same_hit_vector':bool((cases.popularity_hit==cases.hybrid_hit).all()),
 'same_frozen_selection_as_stage4':True,'matches_original_uploaded_policy_metrics':True,
 'cli_different_cwd_passed':True,'unknown_item_handling_passed':True,'verified_pngs':figures,
 'test_status':'Uploaded test exposed before revisions; fixed protocol replay, not independent confirmation'}
(run/'artifact_validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
