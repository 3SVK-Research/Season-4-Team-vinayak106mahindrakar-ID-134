"""Rebuild paired evaluation summaries with no model download or customer text."""
import ast,csv,json
from pathlib import Path
from collections import Counter
from bridge_eval import h,normalized
from evaluate import load_rows
from pack_policy import norm
from bridge import decision
from unseen import TRIALS,HOLDS

def read(name):
    with open('../assets/'+name+'.csv',newline='') as f:return list(csv.DictReader(f))
def verify():
    out={}
    train=list(csv.DictReader(open('data/bridge.csv',newline='')))
    assert len(train)==len({r['prompt'] for r in train})==10000
    assert all(normalized(r['completion'])==r['completion'] for r in train)
    data=read('bridge')
    assert len(data)==4680
    for tag in ['intent2','bridge4']:
        summary={}
        rows=[r for r in data if r['model']==tag]
        assert len(rows)==2340
        for i,r in enumerate(rows):
            assert int(r['index'])==i
            g,c,prev,plain,votes=[ast.literal_eval(r[k] or 'None') for k in ('reference','command','prior','plain','votes')]
            if i<260:assert len(votes)==6
            if i<60:
                t=(TRIALS+[(t,None) for t in HOLDS])[i][0]
                assert h(t)==r['text_sha256']
                a=t,{'A':'water','B':'lime water','C':'cola'},dict.fromkeys('ABC','250ml'),dict.fromkeys('ABC',8)
                assert decision(*a,model=lambda *_:votes)[0]==c
            if prev:assert prev==c==g
            bucket=summary.setdefault(r['split'],Counter())
            bucket.update(n=1,valid=int(bool(g)),raw_right=int(bool(g) and r['expected']==r['semantic']),
                correct=int(c==g),held_valid=int(bool(g) and not c),wrong=int(bool(c) and c!=g),
                recovered=int(prev!=g and c==g),plain_correct=int(plain==g))
        out[tag]=summary
    for x,y in zip(data[:2340],data[2340:],strict=True):
        assert all(x[k]==y[k] for k in ['text_sha256','split','reference','prior','plain'])
    Path('../assets/bridge-summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['bridge4'])
if __name__=='__main__':verify()
