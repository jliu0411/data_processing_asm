"""Shared validation and scoring for trusted local model bundles."""
from pathlib import Path
import os
import warnings
from sklearn.exceptions import InconsistentVersionWarning
import joblib
import numpy as np
import pandas as pd
from src.churn_features import add_features

RAW_COLUMNS = ['gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure', 'PhoneService',
 'MultipleLines', 'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
 'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract', 'PaperlessBilling',
 'PaymentMethod', 'MonthlyCharges', 'TotalCharges']
CATEGORY_LEVELS = {
 'gender': ['Female', 'Male'], 'Partner': ['Yes', 'No'], 'Dependents': ['Yes', 'No'],
 'PhoneService': ['Yes', 'No'], 'MultipleLines': ['Yes', 'No', 'No phone service'],
 'InternetService': ['DSL', 'Fiber optic', 'No'],
 'Contract': ['Month-to-month', 'One year', 'Two year'], 'PaperlessBilling': ['Yes', 'No'],
 'PaymentMethod': ['Electronic check', 'Mailed check', 'Bank transfer (automatic)', 'Credit card (automatic)']}
for _name in ['OnlineSecurity', 'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies']:
 CATEGORY_LEVELS[_name] = ['Yes', 'No', 'No internet service']

def validate_raw(frame, *, allow_unknown=True):
 """Select predictors; reject malformed values; allow blank total charges.

 Extra columns including IDs/labels are discarded. At inference unseen string
 categories follow the fitted encoder's handle_unknown=ignore policy.
 """
 if not isinstance(frame, pd.DataFrame) or frame.empty:
  raise ValueError('Input must be a nonempty table')
 if not frame.columns.is_unique:
  raise ValueError('Duplicate column names are not permitted')
 missing = set(RAW_COLUMNS) - set(frame.columns)
 if missing: raise ValueError(f'Missing required columns: {sorted(missing)}')
 out = frame.loc[:, RAW_COLUMNS].copy()
 for name in ['tenure', 'MonthlyCharges', 'TotalCharges', 'SeniorCitizen']:
  values = out[name]
  blank = values.isna() | values.astype(str).str.strip().eq('')
  numeric = pd.to_numeric(values, errors='coerce')
  if (numeric.isna() & ~blank).any(): raise ValueError(f'{name}: malformed numeric values')
  if np.isinf(numeric.to_numpy(dtype=float)).any() or numeric.lt(0).any():
   raise ValueError(f'{name}: values must be finite and nonnegative')
  if name != 'TotalCharges' and numeric.isna().any():
   raise ValueError(f'{name}: missing values are not permitted')
  if name == 'SeniorCitizen' and not numeric.isin([0, 1]).all(): raise ValueError('SeniorCitizen must be 0 or 1')
  if name == 'tenure' and not numeric.mod(1).eq(0).all(): raise ValueError('tenure must be integer months')
  out[name] = numeric
 for name, levels in CATEGORY_LEVELS.items():
  present = out[name].dropna()
  if not present.map(lambda value: isinstance(value, str)).all(): raise ValueError(f'{name}: expected strings')
  if not allow_unknown and not present.isin(levels).all(): raise ValueError(f'{name}: unexpected categories')
  out[name] = out[name].astype(object).where(out[name].notna(), np.nan)
 return out

def resolve_model_path(model=None):
 root = Path(__file__).resolve().parents[1]
 explicit = model or os.getenv('TELCO_MODEL_PATH')
 if explicit:
  path = Path(explicit)
  return path if path.is_absolute() else root / path
 candidates = [root / 'artifacts/models/churn_bundle.joblib', root / 'reports/generated_artifacts/models/churn_bundle.joblib']
 return next((p for p in candidates if p.is_file()), candidates[0])

def load_bundle(model=None):
 """Trusted artifacts only: joblib deserialization can execute code."""
 try:
  with warnings.catch_warnings():
   warnings.simplefilter('error', InconsistentVersionWarning)
   return joblib.load(resolve_model_path(model))
 except InconsistentVersionWarning as error:
  raise ValueError(f'Model requires scikit-learn {error.original_sklearn_version}; use its matching runtime or a locally regenerated bundle. Do not patch serialized internals.') from error
 except AttributeError as error:
  raise ValueError('Model is incompatible with this runtime; use the recorded training dependencies or regenerate the unchanged training design.') from error

def score_frame(frame, bundle):
 raw = validate_raw(frame)
 if set(bundle['raw_columns']) != set(RAW_COLUMNS): raise ValueError('Unsupported bundle raw schema')
 threshold = float(bundle['threshold'])
 if not np.isfinite(threshold) or not 0 <= threshold <= 1: raise ValueError('Invalid bundle threshold')
 enriched = add_features(raw)
 if set(bundle['feature_columns']) != set(enriched.columns): raise ValueError('Unsupported bundle feature schema')
 pipeline = bundle['pipeline']
 if list(pipeline.classes_) != [0, 1]: raise ValueError('Expected binary classes [0, 1]')
 probs = np.asarray(pipeline.predict_proba(enriched[bundle['feature_columns']]))[:, 1]
 if len(probs) != len(raw) or not np.isfinite(probs).all() or ((probs < 0) | (probs > 1)).any():
  raise ValueError('Invalid probability output')
 return pd.DataFrame({'risk_probability': probs, 'review_flag': probs >= threshold})


def input_diagnostics(frame, bundle):
 """Observed batch quality diagnostics; not an automated drift decision."""
 raw = validate_raw(frame)
 levels = bundle.get('training_categories', CATEGORY_LEVELS)
 return {'rows':len(raw), 'missing_fractions':raw.isna().mean().to_dict(),
         'unknown_category_fractions':{name:float((raw[name].notna() & ~raw[name].isin(values)).mean())
                                       for name,values in levels.items() if name in raw}}
