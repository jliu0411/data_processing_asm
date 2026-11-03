import pandas as pd

SERVICE_COLS = ["OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies"]

def add_features(frame):
    """Deterministic feature engineering; requires no fitted statistics."""
    out = frame.copy()
    out["TotalCharges"] = pd.to_numeric(out["TotalCharges"], errors="coerce")
    out["tenure"] = pd.to_numeric(out["tenure"], errors="coerce")
    out["MonthlyCharges"] = pd.to_numeric(out["MonthlyCharges"], errors="coerce")
    out["SeniorCitizen"] = pd.to_numeric(out["SeniorCitizen"], errors="coerce")
    zero_tenure = out["TotalCharges"].isna() & out["tenure"].eq(0)
    out.loc[zero_tenure, "TotalCharges"] = 0.0
    out["ActiveServiceCount"] = sum(out[c].eq("Yes").astype(int) for c in SERVICE_COLS)
    return out
