"""Score trusted local CSV input; output contains no customer identifiers."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.churn_inference import load_bundle, score_frame

def main():
 parser = argparse.ArgumentParser()
 parser.add_argument('--input', required=True)
 parser.add_argument('--output', default='churn_scores.csv')
 parser.add_argument('--model', help='Trusted bundle; relative paths resolve from project root')
 args = parser.parse_args()
 try:
  result = score_frame(pd.read_csv(args.input), load_bundle(args.model))
  result.to_csv(args.output, index=False)
 except (ValueError, OSError, KeyError) as error:
  parser.exit(2, f'Unable to score CSV: {error}\n')
 print('Scored', len(result), 'records and wrote', args.output)

if __name__ == '__main__': main()
