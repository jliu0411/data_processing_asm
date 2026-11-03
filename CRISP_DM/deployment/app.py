"""Local educational Streamlit demo; no hosted service is claimed."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from src.churn_inference import load_bundle, score_frame, input_diagnostics

st.set_page_config(page_title='Telco churn risk demo', layout='wide')
st.title('Customer churn ? batch scoring demonstration')
st.caption('Educational prototype. Scores describe associations; outreach effectiveness is untested.')
try:
 bundle = load_bundle()
except Exception as error:
 st.error(f'Cannot load the trusted local model artifact: {error}')
 st.stop()
upload = st.file_uploader('Upload CSV with raw predictor fields', type='csv')
if upload:
 try:
  raw = pd.read_csv(upload)
  result = score_frame(raw, bundle)
  quality = input_diagnostics(raw, bundle)
 except Exception as error:
  st.error(f'Unable to score CSV: {error}')
  st.stop()
 with st.expander('Batch input quality'):
  st.json(quality)
 st.metric('Rows scored', len(result))
 st.metric('Flagged for review', int(result.review_flag.sum()))
 st.dataframe(result.head(100), use_container_width=True)
 st.download_button('Download scores without IDs', result.to_csv(index=False).encode(),
                    file_name='churn_scores.csv', mime='text/csv')
 st.info('A controlled trial is needed to evaluate intervention effects.')
