"""Local educational JSON rule demo."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import streamlit as st
from src.rule_bundle import load_bundle,suggest
st.set_page_config(page_title='KDD Grocery Basket Association Rules',layout='centered')
st.title('Grocery basket-completion demo')
st.caption('Offline co-occurrence demonstration. Hybrid did not improve the evaluated popularity baseline; no causal uplift is demonstrated.')
try:model=load_bundle()
except (ValueError,OSError,TypeError,KeyError) as error:
 st.error(f'Cannot load valid local rule bundle: {error}');st.stop()
items=st.multiselect('Products already in the basket',options=model['items'],default=[])
count=st.slider('Number of suggestions',min_value=1,max_value=10,value=3)
fallback=st.checkbox('Fill uncovered suggestions with popular products',value=True)
if st.button('Suggest complementary items',disabled=not items):
 try:suggestions=suggest(items,model,count,fallback)
 except (ValueError,TypeError,KeyError) as error:st.error(str(error));st.stop()
 if suggestions:
  for i,item in enumerate(suggestions,1):st.write(f'{i}. {item}')
 else:st.info('No applicable rules under the selected filters.')
 st.caption('Association heuristics do not measure incremental sales or accepted recommendations.')
