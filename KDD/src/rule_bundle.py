"""Validate a portable, local JSON association-rule bundle."""
import json,math,os
from pathlib import Path
from src.kdd_utils import recommend
ROOT=Path(__file__).resolve().parents[1]

def validate_bundle(bundle):
 if not isinstance(bundle,dict) or not all(name in bundle for name in ['items','popular_items','rules']):
  raise ValueError('Bundle requires items, popular_items and rules')
 items=bundle['items'];popular=bundle['popular_items'];rules=bundle['rules']
 if not isinstance(items,list) or not items or any(not isinstance(x,str) or not x.strip() for x in items) or len(items)!=len(set(items)):
  raise ValueError('Unique nonblank string vocabulary required')
 if not isinstance(popular,list) or len(popular)!=len(set(popular)) or set(popular)!=set(items):
  raise ValueError('Popularity must be a unique ordering of training vocabulary')
 if not isinstance(rules,list):raise ValueError('Rules must be a list')
 for rule in rules:
  if not isinstance(rule,dict):raise ValueError('Each rule must be a mapping')
  lhs=rule.get('antecedent_items');rhs=rule.get('consequent_items')
  if not isinstance(lhs,list) or not lhs or not isinstance(rhs,list) or len(rhs)!=1:
   raise ValueError('Nonempty antecedent and single consequent required')
  if any(not isinstance(x,str) or x not in items for x in lhs+rhs) or len(set(lhs))!=len(lhs) or set(lhs)&set(rhs):
   raise ValueError('Invalid rule item sets')
  for key in ['confidence','lift','support']:
   value=rule.get(key)
   if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or value<=0 or (key!='lift' and value>1):
    raise ValueError(f'Invalid rule metric: {key}')
  if not isinstance(rule.get('joint_count'),int) or isinstance(rule['joint_count'],bool) or rule['joint_count']<1:
   raise ValueError('Positive integer joint_count required')
 return bundle

def load_bundle(path=None):
 supplied=path or os.getenv('KDD_MODEL_PATH')
 path=Path(supplied) if supplied else ROOT/'artifacts/models/kdd_rule_bundle.json'
 if not path.is_absolute():path=ROOT/path
 return validate_bundle(json.loads(path.read_text(encoding='utf-8')))

def suggest(observed,bundle,k=3,fallback=True):
 validate_bundle(bundle)
 return recommend(observed,bundle['rules'],bundle['popular_items'],k=k,fallback=fallback)
