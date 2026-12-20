"""Freeze source predictions without accessing pizza labels."""
from pathlib import Path
import csv,json,re,sys
from bridge_eval import h
from pack_policy import norm
from portions import intake,pizza
from portions_dev import rows
import cafe_protocol as cafe
from menu_probe import inputs
from bridge_cases import cases

def key(t):return re.sub(r'[\W_]+',' ',norm(t)).strip()

def development(folder):
    for tag,i,t,l,g,c in rows(folder):
        yield tag,i,t,l,g,c
    for i,t in enumerate(cafe.data(folder)):
        yield 'coffee',i,t,cafe.MENU,None,None

def excluded(folder):
    seen={key(t) for _,_,t,*_ in development(folder)}
    seen.update(key(a[0]) for _,a,_ in cases(folder))
    for name in ['bridge','portions','intent']:
        with open('data/'+name+'.csv',newline='') as f:
            seen.update(key(r['prompt'].split('Customer: ')[-1]) for r in csv.DictReader(f))
    return seen

def further(folder):
    seen=excluded(folder)
    n=0
    for t,l in list(inputs(folder))[100:]:
        if key(t) in seen:continue
        seen.add(key(t))
        yield 'speech',n,t,l
        n+=1
        if n==160:break
    for line in (folder/'PIZZA_test.json').read_bytes().splitlines():
        r=json.loads(line)
        t=r['test.SRC']
        if key(t) in seen:continue
        seen.add(key(t))
        yield 'pizza',n-160,t,None
        n+=1

def freeze(folder):
    with open('results/portions.jsonl','w') as f:
        for tag,i,t,l in further(folder):
            cmd=intake(t,l) if l else pizza(t)
            print(json.dumps([tag,i,h(t),cmd]),file=f)
if __name__=='__main__':freeze(Path(sys.argv[1]))
