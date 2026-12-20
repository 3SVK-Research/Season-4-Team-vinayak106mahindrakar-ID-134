"""Audit how six catalogue encodings change model predictions. No access to the oracle."""
from itertools import permutations
from intent_data import prompt
from stress_proof import cases
from evaluate import load_rows
from pathlib import Path
import json,sys,re
def variants(text,labels):
    for order in permutations('ABC'):
        mapping=dict(zip('ABC',order))
        yield prompt(text,{k:labels[v] for k,v in mapping.items()}),mapping

def queries():
    for split in ['pack','transfer','field']:
        for r in load_rows('data/'+split+'.jsonl'):
            yield r['prompt'].split('Customer: ')[1],r['labels']
    for args,*_ in cases():yield args[0],args[1]

def audit(text,labels,table):
    votes=[]
    for p,mapping in variants(text,labels):
        raw=table[p].strip()
        m=re.fullmatch(r'(ADD|SUB|SET) ([ABC])',raw)
        votes.append(m[1]+' '+mapping[m[2]] if m else 'ASK' if raw=='ASK' else 'INVALID')
    return votes

def new_inputs():
    existing={r['prompt'] for r in load_rows('results/intent-programs.jsonl')}
    return list(dict.fromkeys(p for t,l in queries() for p,_ in variants(t,l) if p not in existing))
def predict(model_dir):
    from mlx_lm import load,batch_generate
    model,tok=load(model_dir)
    path=Path('results/permutations.jsonl')
    items=new_inputs()
    with path.open('x') as f:
        for i in range(0,len(items),12):
            batch=items[i:i+12]
            tokens=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=True,enable_thinking=False,add_generation_prompt=True) for p in batch]
            out=batch_generate(model,tok,tokens,max_tokens=12,verbose=False)
            for p,s in zip(batch,out.texts,strict=True):print(json.dumps(dict(prompt=p,output=s),ensure_ascii=False),file=f)
            if i%480==0:print(i,len(items),flush=True)
if __name__=='__main__':predict(sys.argv[1])
