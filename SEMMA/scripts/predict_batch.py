"""Replay scores for pre-existing PCA inputs; no real payment feature pipeline."""
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pandas as pd
from src.fraud_inference import load_bundle,score_frame

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--csv',type=Path,required=True);parser.add_argument('--out',type=Path,default=Path('scored.csv'))
 parser.add_argument('--model',type=Path,default=ROOT/'artifacts/models/fraud_bundle.joblib')
 args=parser.parse_args()
 try:
  output=score_frame(pd.read_csv(args.csv),load_bundle(args.model))
  args.out.parent.mkdir(parents=True,exist_ok=True);output.to_csv(args.out,index=False)
 except (ValueError,OSError,KeyError) as error:parser.exit(2,f'Unable to score CSV: {error}\n')
 print(f'Scored {len(output)} rows; {int(output.flagged_for_review.sum())} flagged')
 print('Educational PCA-feature replay, not a payment integration or calibrated-loss estimate.')
if __name__=='__main__':main()
