from pathlib import Path
import ast,json
import pandas as pd
import numpy as np
import pytest
from src.kdd_utils import clean_groceries
ROOT=Path(__file__).resolve().parents[1]

def test_cleaning_exclusion_reasons_and_presence_collapse_trace():
 raw=pd.DataFrame([
 {'Member_number':'001','Date':'03-04-2015','itemDescription':' Whole Milk '},
 {'Member_number':'001','Date':'03-04-2015','itemDescription':'whole milk'},
 {'Member_number':'  ','Date':'03-04-2015','itemDescription':'bread'},
 {'Member_number':'2','Date':'31-02-2015','itemDescription':None},
 {'Member_number':'3','Date':'03-04-2015','itemDescription':'  '}])
 clean,a=clean_groceries(raw)
 assert len(clean)==1 and clean.Member_number.iloc[0]=='001'
 assert clean.Date.iloc[0]==pd.Timestamp('2015-04-03')
 assert a['invalid_rows_excluded']==3 and a['duplicate_member_date_item_lines']==1
 assert a['collapsed_source_row_positions']==[1]
 assert a['presence_collapse_lineage']==[{'source_row_position':1,'retained_source_row_position':0}]
 assert len(raw)==len(clean)+a['invalid_rows_excluded']+a['duplicate_member_date_item_lines']
 assert a['invalid_reason_counts']['blank_member']==1 and a['invalid_reason_counts']['missing_item']==1
 assert a['normalization_variant_collisions']['whole milk']==[' Whole Milk ','whole milk']
 assert {x['source_row_position'] for x in a['excluded_rows']}=={2,3,4}

def test_cleaning_preserves_distinct_product_names():
 data=pd.DataFrame({'Member_number':['1']*3,'Date':['01-01-2015']*3,'itemDescription':['curd','curd cheese','milk/a']})
 assert set(clean_groceries(data)[0].itemDescription)=={'curd','curd cheese','milk/a'}

def test_empty_duplicate_headers_and_all_invalid_are_explicit():
 with pytest.raises(ValueError):clean_groceries(pd.DataFrame())
 data=pd.DataFrame({'Member_number':['1'],'Date':['bad'],'itemDescription':['milk']})
 with pytest.raises(ValueError):clean_groceries(pd.concat([data,data[['Date']]],axis=1))
 clean,a=clean_groceries(data)
 assert clean.empty and a['invalid_rows_excluded']==1 and a['date_min'] is None

def test_full_notebook_shared_utility_ast_parity():
 book=json.loads((ROOT/'notebooks/01_KDD_Groceries_Market_Basket.ipynb').read_text(encoding='utf-8'))
 assert ast.dump(ast.parse(''.join(book['cells'][5]['source'])))==ast.dump(ast.parse((ROOT/'src/kdd_utils.py').read_text(encoding='utf-8')))


def test_baskets_preserve_member_day_and_are_source_row_order_invariant():
 from src.kdd_utils import build_baskets,chronological_split
 rows=[]
 for day in range(1,13):
  for member in ['001','002']:
   for item in ['milk','bread']:
    rows.append({'Member_number':member,'Date':f'{day:02d}-01-2015','itemDescription':item})
 raw=pd.DataFrame(rows)
 a=build_baskets(clean_groceries(raw)[0]);b=build_baskets(clean_groceries(raw.sample(frac=1,random_state=5))[0])
 pd.testing.assert_frame_equal(a,b)
 assert len(a)==24 and a.groupby('Member_number').size().tolist()==[12,12]
 parts=chronological_split(a)
 assert sum(map(len,parts))==24
 assert not set(parts[0].Date)&set(parts[1].Date) and not set(parts[1].Date)&set(parts[2].Date)


@pytest.mark.parametrize('fractions',[(np.nan,.2),(.6,np.inf),(.8,.3),(0,.2)])
def test_bad_chronological_fractions_rejected(fractions):
 from src.kdd_utils import chronological_split
 frame=pd.DataFrame({'Date':pd.date_range('2015-01-01',periods=12)})
 with pytest.raises(ValueError):chronological_split(frame,*fractions)

def test_nat_and_unparsed_basket_dates_rejected():
 from src.kdd_utils import chronological_split
 frame=pd.DataFrame({'Date':list(pd.date_range('2015-01-01',periods=12))+[pd.NaT]})
 with pytest.raises(ValueError,match='dates'):chronological_split(frame)
 with pytest.raises(ValueError,match='dates'):chronological_split(pd.DataFrame({'Date':['01-01-2015']*12}))


@pytest.mark.parametrize('support',[.125,.25,.5,1.0])
@pytest.mark.parametrize('maximum',[1,2,3])
def test_apriori_matches_exhaustive_counts(support,maximum):
 from itertools import combinations
 from math import ceil
 from src.kdd_utils import apriori_itemsets
 transactions=[['a','a','b'],['a','c'],['b','c'],['a','b','c'],['d'],[],['b','d'],['a']]
 sets=[set(x) for x in transactions];universe=sorted(set().union(*sets));expected={}
 for size in range(1,maximum+1):
  for items in combinations(universe,size):
   count=sum(set(items)<=basket for basket in sets)
   if count>=ceil(support*len(sets)-1e-12):expected[frozenset(items)]=count
 result=apriori_itemsets(transactions,support,maximum)
 assert {r.itemset:r['count'] for _,r in result.iterrows()}==expected
 for _,row in result.iterrows():assert row.support==pytest.approx(expected[row.itemset]/len(sets))
 shuffled=apriori_itemsets(list(reversed(transactions)),support,maximum)
 pd.testing.assert_frame_equal(result,shuffled)

def test_explicit_minimum_count_and_bad_transaction_types():
 from src.kdd_utils import apriori_itemsets
 assert len(apriori_itemsets([['a'],['b']],.5,min_count=1))==2
 assert apriori_itemsets([['a'],['b']],.5,min_count=2).empty
 for bad in [[['a',1]],['whole milk']]:
  with pytest.raises(ValueError):apriori_itemsets(bad,.1)
 with pytest.raises(ValueError):apriori_itemsets([['a']],.1,max_len=1.5)

def test_all_directional_rule_values_against_direct_baskets():
 from src.kdd_utils import apriori_itemsets,extract_rules
 transactions=[{'a','b'}]*4+[{'a'}]*2+[{'b'}]
 rules=extract_rules(apriori_itemsets(transactions,.1),min_confidence=.01,min_lift=0,min_joint_count=1)
 assert len(rules)==2
 for _,rule in rules.iterrows():
  lhs=set(rule.antecedents);rhs=set(rule.consequents)
  joint=sum(lhs|rhs<=x for x in transactions);left=sum(lhs<=x for x in transactions);right=sum(rhs<=x for x in transactions);n=len(transactions)
  assert rule.joint_count==joint and rule.antecedent_count==left
  assert rule.support==pytest.approx(joint/n)
  assert rule.confidence==pytest.approx(joint/left)
  assert rule.lift==pytest.approx(joint*n/(left*right))
  assert rule.leverage==pytest.approx(joint/n-left*right/n**2)
 assert extract_rules(apriori_itemsets(transactions,.1),min_confidence=.01,min_lift=0,min_joint_count=5).empty

def test_rule_invalid_metrics_and_duplicate_itemsets_rejected():
 from src.kdd_utils import apriori_itemsets,extract_rules
 fi=apriori_itemsets([['a','b'],['a','b']],.5)
 with pytest.raises(ValueError):extract_rules(fi,min_lift=np.nan)
 with pytest.raises(ValueError):extract_rules(pd.concat([fi,fi]),min_confidence=.1)
 bad=fi.copy();bad.loc[0,'support']=.123
 with pytest.raises(ValueError):extract_rules(bad,min_confidence=.1)


def test_cached_evaluation_matches_original_reference():
 import zipfile
 from src.kdd_utils import apriori_itemsets,extract_rules,basket_completion_metrics,hide_one_per_basket
 with zipfile.ZipFile(ROOT/'reviews/version_snapshots/V1_original.zip') as archive:
  original={};exec(archive.read('src/kdd_utils.py').decode('utf-8'),original)
 transactions=[['a','b']]*10+[['a','c']]*5+[['b','c']]*3
 rules=extract_rules(apriori_itemsets(transactions,.1),min_confidence=.05,min_lift=0,min_joint_count=1)
 examples=hide_one_per_basket(pd.DataFrame({'items':transactions}),42)
 for k in [1,3,5]:
  for fallback in [False,True]:
   assert basket_completion_metrics(examples,rules,['a','b','c','d'],k,fallback)==original['basket_completion_metrics'](examples,rules,['a','b','c','d'],k,fallback)


@pytest.mark.parametrize('k',[0,-1,1.5,True])
def test_recommendation_size_contract(k):
 from src.kdd_utils import recommend
 with pytest.raises(ValueError):recommend(['a'],[],['a','b'],k=k)

def test_string_observed_basket_rejected_and_unknown_items_safe():
 from src.kdd_utils import recommend
 with pytest.raises(ValueError):recommend('whole milk',[],['whole milk'])
 assert recommend(['unknown'],[],['a','b'],k=3)==['a','b']
 assert recommend(['unknown'],[],['a','b'],k=3,fallback=False)==[]

def test_json_bundle_rejects_malformed_metrics_and_item_sets():
 from src.rule_bundle import validate_bundle
 model={'items':['a','b'],'popular_items':['a','b'],'rules':[{'antecedent_items':['a'],'consequent_items':['b'],'confidence':.5,'lift':1.2,'support':.1,'joint_count':2}]}
 validate_bundle(model)
 model['rules'][0]['confidence']=float('nan')
 with pytest.raises(ValueError):validate_bundle(model)
 model['rules'][0]['confidence']=.5;model['rules'][0]['consequent_items']=['a','b']
 with pytest.raises(ValueError):validate_bundle(model)
