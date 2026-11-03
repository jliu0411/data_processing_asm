"""Run the actual notebook in a fresh kernel; keep stage artifacts separate."""
import argparse
import json
import os
from pathlib import Path
import sys
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT.parent / '.review_runtime'
if RUNTIME.exists():
 sys.path.insert(0,str(RUNTIME))
 os.environ['PYTHONPATH']=str(RUNTIME)+os.pathsep+str(ROOT)
 os.environ['JUPYTER_PATH']=str(RUNTIME/'share/jupyter')
import nbformat
from nbclient import NotebookClient

parser=argparse.ArgumentParser()
parser.add_argument('--stage',required=True,choices=['V2','V3'])
args=parser.parse_args()
out=ROOT/'validation/review_runs'/args.stage
out.mkdir(parents=True,exist_ok=True)
os.environ['TELCO_ARTIFACT_DIR']=str(out/'artifacts')
os.environ['TELCO_DATA_PATH']=str(ROOT/'data/raw/Telco-Customer-Churn.csv')
os.environ['MPLBACKEND']='module://matplotlib_inline.backend_inline'
notebook=nbformat.read(ROOT/'notebooks/01_CRISP_DM_Telco_Churn.ipynb',as_version=4)
start=time.monotonic()
status={'stage':args.stage,'started_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'real_data':True,'environment':'Local Windows fresh Jupyter kernel, not Google Colab'}
try:
 nbformat.validate(notebook)
 NotebookClient(notebook,timeout=900,kernel_name='python3',resources={'metadata':{'path':str(ROOT)}}).execute()
 status['success']=True
except Exception as error:
 status['success']=False
 status['error']=f'{type(error).__name__}: {error}'
 raise
finally:
 status['elapsed_seconds']=round(time.monotonic()-start,3)
 status['executed_code_cells']=sum(c.cell_type=='code' and c.execution_count is not None for c in notebook.cells)
 status['total_code_cells']=sum(c.cell_type=='code' for c in notebook.cells)
 nbformat.write(notebook,out/'executed.ipynb')
 (out/'execution_status.json').write_text(json.dumps(status,indent=2),encoding='utf-8')
 print(json.dumps({k:v for k,v in status.items() if k!='error'},indent=2))
