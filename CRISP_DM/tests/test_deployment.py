from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

def test_local_app_loads_actual_compatible_bundle():
 app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'deployment/app.py')).run(timeout=30)
 assert len(app.exception)==0
 assert len(app.error)==0
 assert app.title[0].value.startswith('Customer churn')
