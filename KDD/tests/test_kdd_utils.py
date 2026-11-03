import pandas as pd
import pytest
from src.kdd_utils import (clean_groceries,build_baskets,chronological_split,
    apriori_itemsets,extract_rules, hide_one_per_basket,recommend,basket_completion_metrics,
    holdout_rule_stability,serialize_rules)


def tiny_raw():
    rows=[]
    for d in range(1,21):
        for member in ['1','2']:
            for item in (['milk','bread','eggs'] if member=='1' else ['milk','bread','butter']):
                rows.append({'Member_number':member,'Date':f'{d:02d}-01-2025','itemDescription':item})
    return pd.DataFrame(rows)


def test_clean_and_same_day_baskets():
    raw=tiny_raw()
    raw=pd.concat([raw,raw.iloc[[0]]],ignore_index=True)
    cleaned,audit=clean_groceries(raw)
    assert audit['duplicate_member_date_item_lines']==1
    assert len(cleaned)==len(raw)-1
    baskets=build_baskets(cleaned)
    assert len(baskets)==40
    assert baskets.basket_size.eq(3).all()


def test_missing_columns():
    with pytest.raises(ValueError):clean_groceries(pd.DataFrame({'a':[1]}))


def test_chronological_split_no_date_overlap():
    b=build_baskets(clean_groceries(tiny_raw())[0])
    tr,va,te=chronological_split(b)
    assert len(tr)==24 and len(va)==8 and len(te)==8
    assert tr.Date.max()<va.Date.min()<te.Date.min()


def test_apriori_exact_support():
    t=[{'a','b'},{'a','b'},{'a','c'},{'b','c'}]
    f=apriori_itemsets(t,min_support=.25,max_len=3)
    x={frozenset(r.itemset):r['count'] for _,r in f.iterrows()}
    assert x[frozenset(['a'])]==3
    assert x[frozenset(['a','b'])]==2
    assert frozenset(['a','b','c']) not in x


def test_rules_metrics_and_direction():
    t=[{'a','b'}]*4 + [{'a'}]*2 + [{'b'}]
    f=apriori_itemsets(t,min_support=.2)
    r=extract_rules(f,min_confidence=.5,min_lift=0,min_joint_count=2)
    ab=r[(r.antecedent=='a')&(r.consequent=='b')].iloc[0]
    assert ab.confidence==pytest.approx(4/6)
    assert ab.support==pytest.approx(4/7)
    assert ab.lift==pytest.approx((4/6)/(5/7))


def test_fewer_than_two_baskets_is_not_evaluable():
    b=pd.DataFrame({'items':[('milk',),('bread',)]})
    assert hide_one_per_basket(b)==[]
    result=basket_completion_metrics([],[],['milk'])
    assert result['hit_at_k'] is None


def test_recommend_and_serialize():
    f=apriori_itemsets([['a','b']]*10 + [['a','c']]*2,min_support=.1)
    r=extract_rules(f,min_confidence=.05,min_lift=0,min_joint_count=2)
    assert 'b' in recommend({'a'},r,['c','d'],k=3)
    assert 'b' in recommend({'a'},serialize_rules(r),['c','d'],k=3)


def test_no_items_recommended_from_observed():
    out=recommend({'a','b'},[],['a','b','c'],k=3)
    assert out==['c']


def test_stability_uses_holdout_baskets():
    tr=build_baskets(clean_groceries(tiny_raw())[0])
    rules=extract_rules(apriori_itemsets(tr['items'],min_support=.2),min_confidence=.5,min_lift=0,min_joint_count=2)
    st=holdout_rule_stability(rules,tr,top_n=5)
    assert len(st)>0
    assert st.test_joint_count.max()<=len(tr)


def test_malformed_dates_and_empty_products_are_excluded():
    x=pd.DataFrame([
        {'Member_number':'123','Date':'03-04-2025','itemDescription':' Whole Milk '},
        {'Member_number':'123','Date':'31-02-2025','itemDescription':'coffee'},
        {'Member_number':'123','Date':'03-04-2025','itemDescription':''},
        {'Member_number':None,'Date':'03-04-2025','itemDescription':'butter'},
    ])
    clean,audit=clean_groceries(x)
    assert audit['invalid_rows_excluded']==3
    assert clean.iloc[0].itemDescription=='whole milk'
    assert clean.iloc[0].Date==pd.Timestamp('2025-04-03')


def test_apriori_support_monotonicity():
    t=[['a','b','c'],['a','b'],['a','c'],['b','c'],['a'],['a','b','c']]
    f=apriori_itemsets(t,min_support=.3,max_len=3)
    lookup={frozenset(r.itemset):r.support for _,r in f.iterrows()}
    for full,fsupport in lookup.items():
        for item in full:
            smaller=full-{item}
            if smaller:
                assert lookup[frozenset(smaller)]>=fsupport


def test_rule_mining_rejects_invalid_parameters():
    with pytest.raises(ValueError):apriori_itemsets([['a']],min_support=0)
    with pytest.raises(ValueError):extract_rules(pd.DataFrame(),min_confidence=1.1)


def test_hidden_items_are_never_revealed():
    bs=pd.DataFrame({'items':[('a','b','c') for _ in range(50)]})
    e1=hide_one_per_basket(bs,seed=7)
    e2=hide_one_per_basket(bs,seed=7)
    assert e1==e2
    assert len(e1)==50
    for visible,hidden in e1:
        assert hidden not in visible
        assert len(visible)==2
