"""Check external references after inference. Does not tune the policy."""
from collections import Counter
import csv,hashlib,json,re,sys
from pathlib import Path
from evaluate import load_rows
from bridge_eval import h
from pack_policy import norm
def verify(folder=None):
    if folder:
        from cafe_protocol import data
        from food2 import inputs
        c=data(folder)
        f=list(inputs(folder))
        goldfile=folder/'amazon-coffee.json'
        exrs=[json.loads(x)['EXR'] for x in goldfile.read_text().splitlines()]
        assert all(re.search(r'\((SIZE|TOPPING|STYLE|ROAST_TYPE|QUANTITY) ',s) for s in exrs)
        with open('data/bridge.csv',newline='') as fh:
            training={norm(x['prompt'].split('Customer: ')[1]) for x in csv.DictReader(fh)}
        assert not training.intersection(norm(t) for t in c+[x for x,_ in f])
        from menu_probe import inputs as menu_inputs
        menu=list(menu_inputs(folder))[:100]
    totals={}
    with open('../assets/retail.csv',newline='') as fh:retail=list(csv.DictReader(fh))
    assert len(retail)==3000
    assert all(not r['observed'] or r['observed']==r['expected'] for r in retail)
    for event in ['sale','cancel']:
        rs=[r for r in retail if r['event']==event]
        totals[event]=dict(n=len(rs),eligible=sum(bool(x['expected']) for x in rs),
            served=sum(bool(x['observed']) for x in rs),wrong=0)
    food_refs=json.loads(Path('../assets/food2-references.json').read_text())
    menu_refs=json.loads(Path('../assets/menu-references.json').read_text())
    for tag in ['bridge4','intent2']:
        for split,n in [('cafe',101),('food2',120),('menu',100)]:
            rows=load_rows('results/'+tag+'-'+split+'.jsonl')
            assert len(rows)==n
            counts=Counter()
            for i,r in enumerate(rows):
                assert r['i']==i and len(r['votes'])==6
                if folder:
                    assert h(c[i] if split=='cafe' else f[i][0] if split=='food2' else menu[i][0])==r['sha']
                    if split=='food2':assert r['labels']==f[i][1]
                ref=None if split=='cafe' else (food_refs if split=='food2' else menu_refs).get(str(i))
                cmd=r['cmd']
                raw='ADD '+ref[1] if ref else 'ASK'
                counts.update(n=1,eligible=int(bool(ref)),served=int(bool(cmd) and cmd==ref),
                    correct=int(cmd==ref),wrong=int(bool(cmd) and cmd!=ref),
                    raw_correct=int(r['votes'][0]==raw),raw_action=int(bool(ref) and r['votes'][0]==raw))
            totals[tag+'-'+split]=dict(counts)
    Path('../assets/external-summary.json').write_text(json.dumps(totals,indent=2)+'\n')
    print(totals)
if __name__=='__main__':verify(Path(sys.argv[1]) if len(sys.argv)>1 else None)
