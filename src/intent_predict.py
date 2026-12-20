"""Greedy MLX inference. Deduplicate only byte-identical semantic prompts."""
from intent_data import prompt
from evaluate import load_rows
from pathlib import Path
import sys,json

def inputs():
    for split in ['pack','transfer','field']:
        for row in load_rows('data/'+split+'.jsonl'):
            yield prompt(row['prompt'].split('Customer: ')[1],row['labels'])

def generate(model_dir,mode):
    from mlx_lm import load,batch_generate
    model,tok=load(model_dir)
    raw=mode=='direct' or mode.startswith('arithmetic-')
    demos=[]
    if mode=='few':
        import csv
        with open('data/intent.csv',newline='') as f:train=list(csv.DictReader(f))
        for target in ('ADD A','SET B','SUB C','ASK'):
            r=next(x for x in train if x['completion']==target and x['prompt'].isascii())
            demos.extend([dict(role='user',content=r['prompt']),dict(role='assistant',content=target)])
    if raw:
        split='field' if mode=='direct' else mode.split('-')[1]
        items=[x['prompt'] for x in load_rows('data/'+split+'.jsonl')]
    else:items=list(dict.fromkeys(inputs()))
    path=Path('results',mode+'-programs.jsonl')
    with path.open('x') as f:
        for i in range(0,len(items),12):
            batch=items[i:i+12]
            tokens=[tok.apply_chat_template(demos+[dict(role='user',content=p)],tokenize=True,
                    enable_thinking=False,add_generation_prompt=True) for p in batch]
            response=batch_generate(model,tok,tokens,max_tokens=64 if raw else 12,verbose=False)
            for p,s in zip(batch,response.texts,strict=True):
                print(json.dumps(dict(prompt=p,output=s),ensure_ascii=False),file=f)
            if i%120==0:print(i,len(items),flush=True)
if __name__=='__main__':generate(*sys.argv[1:])
