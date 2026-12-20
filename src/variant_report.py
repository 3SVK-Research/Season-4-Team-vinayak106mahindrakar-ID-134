"""Derive and validate the comparison directly from the released count tables."""
from pathlib import Path
from collections import Counter
import json
from train_variants import make
from variant_eval import probes,questions,decode
import csv
root=Path('../assets')
def report():
    examples=make()
    with open('data/variants.csv',newline='') as f:
        saved=list(csv.DictReader(f))
    assert len(examples)==len(saved)==10000
    assert list(examples.items())==[(r['prompt'],r['completion']) for r in saved]
    assert sum(x=='ASK' for x in examples.values())==5000
    for tag,t,names,g in probes():
        for q,order in questions(t,names):
            assert q not in examples
            if g:assert decode(f'ADD {"ABC"[order.index(g[0])]} {g[1]}',order)==g
    summary=[]
    for name in ['portions2','portions','roles','variants']:
        data=json.loads((root/(name+'-turns.json')).read_text())
        assert sum(v['rows'] for v in data.values())==729
        assert all(v['text_seen']==0 for v in data.values())
        for key,v in data.items():
            for prefix in ['first','stable']:
                assert sum(v.get(prefix+'_'+outcome,0) for outcome in ['wrong','correct','held','invalid'])==v['rows']
            assert v['disagreement']<=v.get('stable_held',0)
        def group(*tags):
            return sum((Counter(data[t]) for t in tags),Counter())
        for label,tags in [('main holds',['main_held']),('restatement holds',['restated_held']),
                           ('all DoorDash',['main_held','restated_held','main_matched','restated_matched']),
                           ('explicit or unique',['unique','specified']),('must ask',['ambiguous','missing','conditional'])]:
            counts=group(*tags)
            summary.append(dict(model=name,subset=label,rows=counts['rows'],
                **{p+'_'+k:counts[p+'_'+k] for p in ['first','stable'] for k in ['correct','wrong','held','invalid']}))
    with (root/'variant-results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(summary)
if __name__=='__main__':report()
