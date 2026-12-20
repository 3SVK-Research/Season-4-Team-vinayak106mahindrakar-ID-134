"""Replay without changing the earlier prediction records."""
from pathlib import Path
import csv,sys,json
from service_probe import final_inputs
from roles import preview
from service import preview as original
from bridge_eval import h

def audit(folder):
    with open('../assets/order-comparison.csv',newline='') as f:refs=list(csv.DictReader(f))
    out=[]
    for (tag,i,t,l),r in zip(final_inputs(folder),refs,strict=True):
        assert r['sha256']==h(t)
        def code(c):return 'ADD '+c[1]+' '+str(c[2]) if c else 'ASK'
        old,new=code(original(t,l)),code(preview(t,l))
        if new!=r['gold']:print('miss',tag,i,t,new,r['gold'])
        out.append([tag,i,h(t),old,new])
    return out
if __name__=='__main__':
    rows=audit(Path(sys.argv[1]))
    with open('results/roles-audit.jsonl','w') as f:
        for r in rows:print(json.dumps(r),file=f)
