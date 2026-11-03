"""Execute a phase prefix or complete notebook in a fresh local kernel."""
import argparse
import json
import os
import sys
import time
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
runtime = ROOT.parent / '.review_runtime'
if runtime.exists():
    sys.path.insert(0, str(runtime))
    os.environ['PYTHONPATH'] = str(runtime) + os.pathsep + str(ROOT)
    os.environ['JUPYTER_PATH'] = str(runtime / 'share/jupyter')
import nbformat
from nbclient import NotebookClient

parser = argparse.ArgumentParser()
parser.add_argument('--stage', required=True)
parser.add_argument('--through', type=int, default=23)
args = parser.parse_args()
output = ROOT / 'validation/review_runs' / args.stage
output.mkdir(parents=True, exist_ok=True)
os.environ['KDD_ARTIFACT_DIR'] = str(output / 'artifacts')
os.environ['KDD_DATA_PATH'] = str(ROOT / 'data/raw/Groceries_dataset.csv')
os.environ.pop('KDD_SMOKE_TEST', None)
os.environ['MPLBACKEND'] = 'module://matplotlib_inline.backend_inline'
book = nbformat.read(ROOT / 'notebooks/01_KDD_Groceries_Market_Basket.ipynb', as_version=4)
book.cells = book.cells[:args.through+1]
status = {'stage': args.stage, 'started_utc': datetime.now(timezone.utc).isoformat(),
          'through_original_cell': args.through, 'real_dataset': True,
          'environment': 'Local Windows fresh Jupyter kernel; not Google Colab'}
started = time.monotonic()
try:
    nbformat.validate(book)
    NotebookClient(book, timeout=1800, kernel_name='python3', resources={'metadata': {'path': str(ROOT)}}).execute()
    status['success'] = True
except Exception as error:
    status['success'] = False
    status['error'] = str(error)
    raise
finally:
    status['seconds'] = round(time.monotonic()-started, 3)
    status['executed_code_cells'] = sum(c.cell_type == 'code' and c.execution_count is not None for c in book.cells)
    status['total_code_cells'] = sum(c.cell_type == 'code' for c in book.cells)
    nbformat.write(book, output / 'executed.ipynb')
    (output / 'execution_status.json').write_text(json.dumps(status, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in status.items() if k != 'error'}, indent=2))
