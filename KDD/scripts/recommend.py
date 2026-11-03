"""Local JSON basket-completion replay; not a hosted retail service."""
from pathlib import Path
import sys,argparse,json
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.rule_bundle import load_bundle,suggest

def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--model');parser.add_argument('--basket',required=True);parser.add_argument('--top',type=int,default=3)
 parser.add_argument('--rules-only',action='store_true');args=parser.parse_args()
 try:
  model=load_bundle(args.model)
  basket=sorted(set(x.strip().lower() for x in args.basket.split(',') if x.strip()))
  if not basket:raise ValueError('At least one item required')
  result=suggest(basket,model,args.top,not args.rules_only)
 except (ValueError,OSError,KeyError,TypeError) as error:parser.exit(2,f'Unable to suggest items: {error}\n')
 print(json.dumps({'input_items':basket,'unknown_items':[x for x in basket if x not in model['items']],
 'suggested_items':result,'basis':'offline rules only' if args.rules_only else 'offline rules plus training popularity; no demonstrated online effect'},indent=2))
if __name__=='__main__':main()
