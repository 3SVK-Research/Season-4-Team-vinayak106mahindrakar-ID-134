"""Pair diagnostic: separate robust decisions from simply repeating the same answer."""
from collections import defaultdict
import json,csv,random
from pathlib import Path
from evaluate import load_rows
from replay import replay

def interval(v):
    rng=random.Random(141)
    values=sorted(sum(rng.choices(v,k=len(v)))/len(v) for _ in range(5000))
    return [round(100*values[i],2) for i in (125,4874)]

def sensitivity():
    rows=load_rows('data/pack.jsonl')
    decisions=defaultdict(list)
    with open('../assets/decisions.csv') as f:
        for x in csv.DictReader(f):decisions[x['policy']].append(x)
    results={}
    for name,ds in decisions.items():
        assert len(ds)==len(rows)
        strata=defaultdict(lambda:dict(n=0,both=0,changed=0))
        clusters=defaultdict(list)
        for i in range(0,len(rows),2):
            a,b=rows[i:i+2]
            x,y=ds[i:i+2]
            assert a['pair']==b['pair']==x['pair']==y['pair']
            assert a['cart']==b['cart'] and a['labels']==b['labels']
            assert a['prompt'].split('Customer: ')[1]==b['prompt'].split('Customer: ')[1]
            assert sum(a['packs'][k]!=b['packs'][k] for k in a['packs'])==1
            def state(z):
                cmd=json.loads(z['command'])
                return replay(a['cart'],[[cmd]])[1] if cmd is not None else None
            if a['status']==b['status']=='ask':k='both_hold'
            elif a['status']!=b['status']:k='one_hold'
            elif a['final']!=b['final']:k='different_counts'
            else:k='same_counts'
            g=strata[k]
            g['n']+=1
            g['both']+=int(x['correct'])*int(y['correct'])
            g['changed']+=int(state(x)!=state(y))
            for j,z in enumerate([x,y],i):
                clusters[a['kind']].append(int(z['correct'])-int(decisions['4B'][j]['correct']))
        assert len(clusters)==10 and all(len(v)==96 for v in clusters.values())
        paired=[sum(x)/len(x) for x in clusters.values()]
        results[name]=dict(by_pair_type=strata,by_kind_95pp=interval(paired))
        print(name,[(k,v['both'],v['changed'],v['n']) for k,v in strata.items()],interval(paired))
    Path('../assets/sensitivity.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':sensitivity()
