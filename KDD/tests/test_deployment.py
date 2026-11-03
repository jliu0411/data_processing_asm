from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]

def test_local_app_loads_actual_json_and_suggests(monkeypatch):
 model=ROOT/'artifacts/models/kdd_rule_bundle.json'
 if not model.exists():model=ROOT/'validation/review_runs/Phase_05_V2/artifacts/models/kdd_rule_bundle.json'
 if not model.exists():pytest.skip('Real-data rule bundle has not been generated')
 monkeypatch.setenv('KDD_MODEL_PATH',str(model))
 app=AppTest.from_file(str(ROOT/'deployment/app.py')).run(timeout=20)
 assert not app.exception and not app.error
 app.multiselect[0].set_value(['fruit/vegetable juice']).run()
 app.button[0].click().run()
 assert not app.exception and not app.error
 assert any('rolls/buns' in element.value for element in app.markdown)
