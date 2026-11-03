import numpy as np
import pandas as pd
import pytest
from src.fraud_utils import MODEL_COLS, validate_data, classification_metrics, review_at_capacity


def frame():
    df = pd.DataFrame({name:[0.0, 1.0] for name in MODEL_COLS})
    df["Time"] = [0., 1.]
    df["Class"] = [0, 1]
    return df


def test_schema_valid():
    validate_data(frame())


def test_schema_missing():
    with pytest.raises(ValueError, match="Missing"):
        validate_data(frame().drop(columns=["V7"]))


def test_schema_negative_amount():
    df = frame(); df.loc[1,"Amount"]=-1
    with pytest.raises(ValueError, match="non-negative"):
        validate_data(df)


def test_nonfinite():
    df = frame();df.loc[0,"V4"]=np.nan
    with pytest.raises(ValueError, match="Non-finite"):
        validate_data(df)


def test_metrics():
    m = classification_metrics([0,0,1,1], [0.1,0.2,0.6,0.9], 0.5)
    assert m["precision"] == 1 and m["recall"] == 1
    assert m["average_precision"] == 1


def test_capacity():
    m = review_at_capacity([0,1,0,1,0], [0.1,0.8,0.2,0.9,0.3], 0.4)
    assert m["reviewed"] == 2 and m["fraud_found"] == 2
    assert m["recall_at_k"] == 1


def test_invalid_capacity():
    with pytest.raises(ValueError):
        review_at_capacity([1], [0.9], 0)


def test_no_positive_roc():
    m = classification_metrics([0,0], [0.1,0.2], 0.5)
    assert m["roc_auc"] is None


def test_timestamp_ties_stay_in_one_partition():
    from src.fraud_utils import chronological_partitions
    data=frame().iloc[[0]*10].copy();data['Time']=[0,1,2,3,4,5,5,6,7,8]
    ordered,train,val,test=chronological_partitions(data)
    assert len(train)+len(val)+len(test)==10
    assert train.Time.max()<val.Time.min()<test.Time.min()
    assert train.Time.eq(5).sum()==2
