"""Runs notebook fully against clearly labeled synthetic fixture; never report metrics as Kaggle results."""
from pathlib import Path
import json, tempfile, os, random
import pandas as pd, numpy as np, nbformat

root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='kdd-synth-') as temp:
    temp=Path(temp)
    rng=np.random.default_rng(802)
    rows=[]
    patterns=[['whole milk','yogurt','rolls/buns'], ['other vegetables','whole milk','yogurt'],
              ['citrus fruit','tropical fruit','soda'],['frankfurter','rolls/buns','soda'],
              ['whole milk','other vegetables','rolls/buns'],['pip fruit','butter','yogurt']]
    extra=['coffee','chocolate','domestic eggs','canned beer','pastry','sausage']
    for i in range(125):
        date=(pd.Timestamp('2025-01-01')+pd.Timedelta(days=i)).strftime('%d-%m-%Y')
        for j in range(11):
            group=patterns[(i*3+j)%len(patterns)]
            items=set(group)
            if rng.random()<.5:items.add(str(rng.choice(extra)))
            if rng.random()<.2:items.discard(group[2])
            for item in items:
                rows.append({'Member_number':str(j+1000),'Date':date,'itemDescription':item})
    fixture=temp/'SYNTHETIC_ONLY_Groceries_dataset.csv'
    pd.DataFrame(rows).to_csv(fixture,index=False)
    nb=nbformat.read(root/'notebooks/01_KDD_Groceries_Market_Basket.ipynb',as_version=4)
    old=os.environ.copy()
    os.environ['KDD_DATA_PATH']=str(fixture)
    os.environ['KDD_ARTIFACT_DIR']=str(temp/'synthetic_artifacts')
    os.chdir(temp)
    try:
        import matplotlib
        matplotlib.use('Agg')
        namespace={'__name__':'__main__'}
        executed=0
        for ix,cell in enumerate(nb.cells):
            if cell.cell_type=='code':
                print('Running code cell',executed+1,'notebook index',ix,flush=True)
                exec(compile(cell.source,f'notebook_cell_{ix}','exec'),namespace,namespace)
                executed+=1
        metrics=json.loads((temp/'synthetic_artifacts/metrics/summary.json').read_text())
        txt=("**SYNTHETIC-ONLY SMOKE TEST — NOT REAL DATA**\n\n"
             +f"Notebook code cells completed: {executed}\n"
             +f"Synthetic purchase rows: {metrics['dataset_counts']['purchase_lines']}\n"
             +f"Synthetic reconstructed baskets: {metrics['dataset_counts']['baskets_total']}\n"
             +f"Synthetic rules: {metrics['train_n_rules']}\n"
             +f"Holdout policy metrics from synthetic data are omitted intentionally.\n")
        (root/'validation/SYNTHETIC_ONLY_smoke_summary.md').write_text(txt)
        print(txt)
    finally:
        os.environ.clear();os.environ.update(old)
