"""Greedy model comparison. Only normalized decisions and input hashes are archived."""
import hashlib,json,csv,sys
from pathlib import Path
from collections import Counter
from intent_data import prompt
from permutation import variants,audit
from bridge_cases import cases
from bridge import decision
from proof import compile_edit
from evaluate import load_rows
from replay import replay

def h(s):
    return hashlib.sha256(s.encode()).hexdigest()
def demos(folder):
    yield from cases(folder)
    for s in ('field','pack','transfer'):
        for r in load_rows('data/'+s+'.jsonl'):
            gold=None if r['status']=='ask' else json.loads(r['completion'])[0][0]
            yield s,(r['prompt'].split('Customer: ')[1],r['labels'],r['packs'],r['cart']),gold

def queries(rows):
    for name,(t,l,p,c),gold in rows:
        if name in ('field','pack','transfer'):yield prompt(t,l)
        else:
            for q,_ in variants(t,l):yield q

def generate(directory,items,adapter=None):
    from mlx_lm import load,batch_generate
    model,tok=load(directory,adapter_path=adapter)
    items=list(dict.fromkeys(items))
    result={}
    for i in range(0,len(items),8):
        batch=items[i:i+8]
        tokens=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=True,
            enable_thinking=False,add_generation_prompt=True) for p in batch]
        out=batch_generate(model,tok,tokens,max_tokens=12,verbose=False)
        for q,y in zip(batch,out.texts,strict=True):result[q]=y.strip()
        if i%320==0:print(i,len(items),flush=True)
    return result

def normalized(y):
    import re
    return y if re.fullmatch('(?:ADD|SET|SUB) [ABC]|ASK',y) else 'INVALID'

def run(folder,directory,model):
    rows=list(demos(folder))
    table=generate(directory,queries(rows))
    path=Path('results/'+model+'-audit.jsonl')
    with path.open('x') as f:
        for q,v in table.items():
            print(json.dumps([h(q),normalized(v)]),file=f)

def score(rows,model):
    table=dict(load_rows('results/'+model+'-audit.jsonl'))
    prompts={q:table[h(q)] for q in queries(rows)}
    assert len(prompts)==len(table)
    results=[]
    for i,(name,args,ref) in enumerate(rows):
        t,l,p,c=args
        intake=name in ('woz','self')
        y=prompts[prompt(t,l)]
        expect=('SET' if ref[0]=='set' else 'SUB' if ref[2]<0 else 'ADD')+' '+ref[1] if ref else None
        base=compile_edit(*args,order_mode=intake)[0]
        plain=decision(*args,order_mode=intake)[0]
        votes=audit(t,l,prompts) if name in ('woz','self','freeform') else []
        got,why=decision(*args,order_mode=intake,model=lambda t,l:votes)
        if got:assert replay(c,[[got]])[0]=='ok'
        results.append(dict(split=name,index=i,model=model,text_sha256=h(t),expected=expect,semantic=y,
            votes=votes,prior=base,plain=plain,reference=ref,command=got,why=why.replace('4B verified count','model verified count')))
    return results

def summarize(rows):
    for split in dict.fromkeys(x['split'] for x in rows):
        subset=[x for x in rows if x['split']==split]
        a=[x for x in subset if x['reference']]
        print(rows[0]['model'],split,'n',len(subset),'raw action+item',sum(x['expected']==x['semantic'] for x in a),len(a),
          'system',sum(x['command']==x['reference'] for x in subset),'wrong',sum(bool(x['command']) and x['command']!=x['reference'] for x in subset))
def compare(folder):
    rows=list(demos(folder))
    with open('../assets/bridge.csv','w',newline='') as f:
        for m in ('intent2','bridge4'):
            data=score(rows,m)
            if m=='intent2':
                w=csv.DictWriter(f,fieldnames=data[0])
                w.writeheader()
            w.writerows(data)
            summarize(data)
if __name__=='__main__':
    folder=Path(sys.argv[1])
    if len(sys.argv)==2:compare(folder)
    else:run(folder,*sys.argv[2:])
