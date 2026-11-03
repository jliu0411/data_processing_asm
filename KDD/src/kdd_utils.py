"""Transparent, deterministic basket construction, Apriori and rule-based assessment.

All measurements are transaction-level. A basket is member_id + date, a proxy
for an actual receipt (no receipt identifier exists in the source dataset).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from math import ceil, log1p, sqrt
from typing import Iterable
import numpy as np
import pandas as pd

REQUIRED = {"Member_number", "Date", "itemDescription"}


def clean_groceries(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Conservative label cleaning; audit exclusions and binary-presence collapse."""
    if not isinstance(raw,pd.DataFrame) or raw.empty:
        raise ValueError('Nonempty purchase-line table required')
    if not raw.columns.is_unique:
        raise ValueError('Duplicate column names are ambiguous')
    missing=REQUIRED-set(raw.columns)
    if missing:raise ValueError(f'Required columns absent: {sorted(missing)}')
    df=raw[sorted(REQUIRED)].copy().reset_index(drop=True)
    null_by_col={name:int(df[name].isna().sum()) for name in sorted(REQUIRED)}
    original_products=df.itemDescription.astype('string')
    df['Member_number']=df.Member_number.astype('string').str.strip()
    df['itemDescription']=original_products.str.strip().str.lower()
    df['Date']=pd.to_datetime(df.Date,format='%d-%m-%Y',errors='coerce')
    reasons={'missing_member':df.Member_number.isna(),
      'blank_member':df.Member_number.eq('').fillna(False),
      'missing_item':df.itemDescription.isna(),'blank_item':df.itemDescription.eq('').fillna(False),
      'invalid_or_missing_date':df.Date.isna()}
    invalid=pd.DataFrame(reasons).any(axis=1)
    excluded=[{'source_row_position':int(i),'reasons':[key for key,flag in reasons.items() if bool(flag.iloc[i])]} for i in range(len(df)) if invalid.iloc[i]]
    df=df.loc[~invalid].copy()
    repeats=df.duplicated(['Member_number','Date','itemDescription'])
    collapsed_positions=df.index[repeats].astype(int).tolist()
    first_positions=pd.Series(df.index,index=df.index).groupby([df.Member_number,df.Date,df.itemDescription],sort=False).transform('min')
    collapse_lineage=[{'source_row_position':int(i),'retained_source_row_position':int(first_positions.loc[i])} for i in collapsed_positions]
    # Keep exact raw variants; no fuzzy matching, punctuation stripping or stemming.
    variants={str(name):sorted(set(original_products.loc[group.index].dropna().tolist()))
              for name,group in df.groupby('itemDescription',sort=True)}
    collisions={name:names for name,names in variants.items() if len(names)>1}
    df=df.drop_duplicates(['Member_number','Date','itemDescription'])
    audit={'raw_purchase_lines':len(raw),'null_by_column':null_by_col,
      'invalid_rows_excluded':int(invalid.sum()),'invalid_reason_counts':{key:int(flag.sum()) for key,flag in reasons.items()},
      'reason_counts_overlap':True,'excluded_rows':excluded,'duplicate_member_date_item_lines':int(repeats.sum()),
      'collapsed_source_row_positions':collapsed_positions,'presence_collapse_lineage':collapse_lineage,'normalization_variant_collisions':collisions,
      'unique_members':int(df.Member_number.nunique()),'unique_items':int(df.itemDescription.nunique()),
      'clean_unique_member_date_item_lines':len(df),
      'date_min':df.Date.min().date().isoformat() if len(df) else None,
      'date_max':df.Date.max().date().isoformat() if len(df) else None,
      'collapse_policy':'Presence only; repeat lines may represent quantities or separate same-day visits, not errors'}
    assert len(raw)==len(df)+audit['invalid_rows_excluded']+audit['duplicate_member_date_item_lines']
    return df,audit


def build_baskets(clean: pd.DataFrame) -> pd.DataFrame:
    if not set(REQUIRED).issubset(clean.columns):
        raise ValueError("Expected cleaned grocery records")
    baskets = (clean.groupby(["Member_number", "Date"], sort=True, observed=True)["itemDescription"]
               .agg(lambda s: tuple(sorted(set(s.dropna()))))
               .reset_index(name="items"))
    if baskets.empty:
        raise ValueError("No baskets after cleaning")
    if baskets["items"].map(len).min() < 1:
        raise ValueError("Empty basket found")
    baskets["basket_size"] = baskets["items"].map(len)
    return baskets


def chronological_split(baskets: pd.DataFrame, train_frac: float = .6, val_frac: float = .2):
    """Split by unique *dates*, no day shared across partitions."""
    if not isinstance(baskets,pd.DataFrame) or baskets.empty or 'Date' not in baskets:
        raise ValueError('Nonempty basket frame with Date required')
    if not pd.api.types.is_datetime64_any_dtype(baskets.Date) or baskets.Date.isna().any():
        raise ValueError('Basket dates must be parsed datetime values without NaT')
    if not all(isinstance(v,(int,float,np.number)) and np.isscalar(v) and np.isfinite(v) for v in [train_frac,val_frac]):
        raise ValueError('Finite numeric fractions required')
    if train_frac <= 0 or val_frac <= 0 or train_frac + val_frac >= 1:
        raise ValueError("Invalid fractions")
    ds = sorted(pd.to_datetime(baskets["Date"].unique()))
    if len(ds) < 6:
        raise ValueError("Need at least six distinct dates")
    n1, n2 = max(1, int(len(ds)*train_frac)), max(1,int(len(ds)*val_frac))
    train_end = ds[n1 - 1]
    val_end = ds[n1+n2 - 1]
    tr = baskets.loc[baskets.Date <= train_end].copy().reset_index(drop=True)
    va = baskets.loc[(baskets.Date > train_end) & (baskets.Date <= val_end)].copy().reset_index(drop=True)
    te = baskets.loc[baskets.Date > val_end].copy().reset_index(drop=True)
    if min(map(len, (tr, va, te))) == 0:
        raise ValueError("Empty partition; revise fractions")
    assert tr.Date.max() < va.Date.min() and va.Date.max() < te.Date.min()
    assert len(tr)+len(va)+len(te)==len(baskets)
    return tr, va, te


def apriori_itemsets(transactions: Iterable[Iterable[str]], min_support: float = .003,
                     max_len: int = 3, min_count: int = 1) -> pd.DataFrame:
    """Vertical TID-set Apriori; count each item no more than once per basket."""
    if not isinstance(min_support,(int,float,np.number)) or not np.isfinite(min_support) or not 0<min_support<=1:
        raise ValueError('Invalid support')
    if any(not isinstance(v,(int,np.integer)) or isinstance(v,(bool,np.bool_)) or v<1 for v in [max_len,min_count]):
        raise ValueError('max_len and min_count must be positive integers')
    baskets=[]
    for transaction in transactions:
        if isinstance(transaction,(str,bytes)):
            raise ValueError('Each transaction must be an iterable of item labels, not a string')
        items=list(transaction)
        if any(not isinstance(item,str) or not item.strip() for item in items):
            raise ValueError('Nonblank string product labels required')
        baskets.append(frozenset(items))
    n = len(baskets)
    if not n:
        raise ValueError("No transactions")
    required = max(min_count, ceil(min_support*n - 1e-12))
    tids = defaultdict(set)
    for i, basket in enumerate(baskets):
        for item in basket:
            tids[item].add(i)
    counts = {}
    prev = set()
    for item, ids in tids.items():
        if len(ids) >= required:
            key = (item,)
            counts[key] = len(ids)
            prev.add(key)
    for k in range(2, max_len+1):
        prev_sorted = sorted(prev)
        candidates = set()
        for i, left in enumerate(prev_sorted):
            for right in prev_sorted[i+1:]:
                combo = tuple(sorted(set(left)|set(right)))
                if len(combo) != k:
                    continue
                if all(tuple(x) in prev for x in combinations(combo, k-1)):
                    candidates.add(combo)
        next_level = set()
        for combo in sorted(candidates):
            first = min(combo, key=lambda x:len(tids[x]))
            ids = tids[first].copy()
            for item in combo:
                if item != first:
                    ids.intersection_update(tids[item])
                if len(ids) < required:
                    break
            if len(ids) >= required:
                counts[combo] = len(ids)
                next_level.add(combo)
        prev = next_level
        if not prev:
            break
    rows = [{"itemset":frozenset(k),"itemset_str":" | ".join(k), "n_items":len(k),
             "count":v,"support":v/n} for k,v in counts.items()]
    return (pd.DataFrame(rows, columns=["itemset","itemset_str","n_items","count","support"])
            .sort_values(["n_items","support","itemset_str"],ascending=[True,False,True]).reset_index(drop=True))


def extract_rules(itemsets: pd.DataFrame, min_confidence: float = .08, min_lift:float = 1.01,
                  min_joint_count: int = 10) -> pd.DataFrame:
    """Directional single-consequent rules with empirical support/confidence/lift."""
    if not all(isinstance(v,(int,float,np.number)) and np.isfinite(v) for v in [min_confidence,min_lift]):
        raise ValueError('Finite numeric rule criteria required')
    if not 0<min_confidence<=1 or min_lift<0 or not isinstance(min_joint_count,(int,np.integer)) or isinstance(min_joint_count,(bool,np.bool_)) or min_joint_count<1:
        raise ValueError('Invalid rule criteria')
    if not {'itemset','count','support'}.issubset(itemsets.columns):
        raise ValueError('Itemset/count/support columns required')
    if not itemsets.empty:
        counts=itemsets['count'].to_numpy(dtype=float);supports=itemsets['support'].to_numpy(dtype=float)
        if not np.isfinite(counts).all() or not np.isfinite(supports).all() or np.any(counts<1) or np.any(counts!=np.floor(counts)) or np.any((supports<=0)|(supports>1)):
            raise ValueError('Invalid itemset counts or supports')
        denominators=counts/supports
        if not np.allclose(denominators,denominators[0],rtol=1e-9,atol=1e-9) or not np.isclose(denominators[0],round(denominators[0])):
            raise ValueError('Inconsistent basket support denominators')
        keys=[frozenset(x) for x in itemsets.itemset]
        if len(keys)!=len(set(keys)) or any(not x for x in keys):raise ValueError('Duplicate or empty itemsets')
    lookup = {frozenset(row.itemset): (int(row["count"]), float(row.support))
              for _,row in itemsets.iterrows()}
    rows = []
    for itemset, (joint_count, joint_sup) in lookup.items():
        if len(itemset) < 2 or joint_count < min_joint_count:
            continue
        for consequent in sorted(itemset):
            antecedent = itemset-{consequent}
            if antecedent not in lookup or frozenset([consequent]) not in lookup:
                continue
            antecedent_count, ante_sup = lookup[antecedent]
            consequent_sup = lookup[frozenset([consequent])][1]
            if joint_count>antecedent_count or joint_sup>ante_sup or joint_sup>consequent_sup:
                raise ValueError('Joint support exceeds subset support')
            confidence = joint_count / antecedent_count
            lift = confidence / consequent_sup
            if confidence < min_confidence or lift < min_lift:
                continue
            rows.append({"antecedents":frozenset(antecedent), "consequents":frozenset([consequent]),
                         "antecedent":" | ".join(sorted(antecedent)), "consequent":consequent,
                         "antecedent_count":antecedent_count,"joint_count":joint_count,
                         "support":joint_sup,"confidence":confidence,"lift":lift,
                         "leverage":joint_sup - ante_sup*consequent_sup,
                         "antecedent_support":ante_sup,"consequent_support":consequent_sup})
    columns=["antecedents","consequents","antecedent","consequent","antecedent_count",
             "joint_count","support","confidence","lift","leverage","antecedent_support","consequent_support"]
    return (pd.DataFrame(rows,columns=columns)
            .sort_values(["lift","joint_count","antecedent","consequent"],ascending=[False,False,True,True])
            .reset_index(drop=True))


def item_popularity(transactions) -> list[str]:
    counts=Counter(item for t in transactions for item in set(t))
    return [name for name,_ in sorted(counts.items(),key=lambda x:(-x[1], x[0]))]


def hide_one_per_basket(baskets:pd.DataFrame, seed:int=42) -> list[tuple[frozenset, str]]:
    """Deterministic offline task: hide one product in every multi-item basket."""
    rng=np.random.default_rng(seed)
    observations=[]
    for items in baskets["items"]:
        items=sorted(set(items))
        if len(items)<2:
            continue
        hidden = items[int(rng.integers(len(items)))]
        observations.append((frozenset(items)-{hidden},hidden))
    return observations


def recommend(observed: Iterable[str], rules: pd.DataFrame | list[dict], popular: list[str],
              k:int=3, fallback:bool=True) -> list[str]:
    if not isinstance(k,(int,np.integer)) or isinstance(k,(bool,np.bool_)) or k<1:
        raise ValueError('k must be a positive integer')
    if isinstance(observed,(str,bytes)):
        raise ValueError('Observed basket must contain item labels, not a single string')
    observed=list(observed)
    if any(not isinstance(x,str) or not x.strip() for x in observed):
        raise ValueError('Nonblank string basket items required')
    seen=frozenset(observed)
    candidates={}
    records=rules.to_dict("records") if isinstance(rules,pd.DataFrame) else rules
    for rule in records:
        lhs = frozenset(rule.get("antecedents",rule.get("antecedent_items",[])))
        rhs = next(iter(rule.get("consequents",rule.get("consequent_items",[]))),None)
        if not lhs or not lhs.issubset(seen) or rhs is None or rhs in seen:
            continue
        score=float(rule["confidence"])*log1p(float(rule["lift"]))*sqrt(float(rule["joint_count"]))
        candidates[rhs]=max(candidates.get(rhs,0),score)
    result = [x for x,_ in sorted(candidates.items(),key=lambda x:(-x[1],x[0]))][:k]
    if fallback and len(result)<k:
        result.extend([x for x in popular if x not in seen and x not in result][:k-len(result)])
    return result


def basket_completion_metrics(examples:list[tuple[frozenset,str]], rules, popular:list[str],
                              k:int=3, fallback:bool=True) -> dict:
    if not examples:
        return {"n_evaluable_baskets":0,"hit_at_k":None,"rule_coverage":None,"k":k}
    records=rules.to_dict('records') if isinstance(rules,pd.DataFrame) else rules
    matches=0; covered=0
    for observed,hidden in examples:
        rule_recs=recommend(observed,records,popular,k=k,fallback=False)
        covered+=bool(rule_recs)
        pred=list(rule_recs)
        if fallback and len(pred)<k:
            pred.extend([x for x in popular if x not in observed and x not in pred][:k-len(pred)])
        matches+=hidden in pred
    return {"n_evaluable_baskets":len(examples), "hit_at_k":matches/len(examples),
            "rule_coverage":covered/len(examples),"k":k}


def holdout_rule_stability(rules:pd.DataFrame, test_baskets:pd.DataFrame,top_n=20):
    """Entire-basket support/confidence on held-out period; *not* intervention effect."""
    rows=[]
    items=[frozenset(b) for b in test_baskets["items"]]
    n=len(items)
    for _,r in rules.head(top_n).iterrows():
        lhs=frozenset(r.antecedents); rhs=frozenset(r.consequents)
        lhs_n=sum(lhs.issubset(b) for b in items)
        joint_n=sum((lhs|rhs).issubset(b) for b in items)
        rhs_n=sum(rhs.issubset(b) for b in items)
        conf=joint_n/lhs_n if lhs_n else None
        lift=conf/(rhs_n/n) if (conf is not None and rhs_n) else None
        rows.append({"antecedent":r.antecedent,"consequent":r.consequent,
                     "train_joint_count":int(r.joint_count), "train_confidence":float(r.confidence),
                     "train_lift":float(r.lift), "test_antecedent_count":lhs_n,
                     "test_joint_count":joint_n,"test_support":joint_n/n if n else None,
                     "test_confidence":conf,"test_lift":lift,
                     "test_baskets":n,"test_consequent_count":rhs_n,
                     "test_consequent_support":rhs_n/n if n else None,
                     "no_test_antecedent":lhs_n==0,"test_low_joint_count":joint_n<10})
    return pd.DataFrame(rows)


def serialize_rules(rules:pd.DataFrame) -> list[dict]:
    return [{"antecedent_items":sorted(r.antecedents),"consequent_items":sorted(r.consequents),
             "confidence":float(r.confidence),"lift":float(r.lift),
             "support":float(r.support),"joint_count":int(r.joint_count)}
            for _,r in rules.iterrows()]
