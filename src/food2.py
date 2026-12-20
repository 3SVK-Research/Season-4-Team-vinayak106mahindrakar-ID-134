"""Additional spoken probe, excluding repeated sentences and identifiers in outputs."""
import json,re,hashlib,csv,sys
from pathlib import Path
from bridge_cases import cases
from bridge_eval import h,generate,variants,audit,decision
from pack_policy import norm
CATALOGUES=[('pizza','cheese pizza','pepperoni pizza'),('burger','cheeseburger','hamburger'),
    ('fries','french fries','onion rings'),('coke','diet coke','sprite'),('salad','caesar salad','garden salad'),
    ('sandwich','chicken sandwich','turkey sandwich'),('burrito','taco','quesadilla')]
def inputs(folder):
    avoid={norm(t) for s,(t,*rest),r in cases(folder)}
    with open('data/bridge.csv',newline='') as f:
        avoid.update(norm(r['prompt'].split('Customer: ')[1]) for r in csv.DictReader(f))
    buf=(folder/'food-ordering.json').read_bytes()
    print('Source SHA256',hashlib.sha256(buf).hexdigest())
    seen=set()
    for d in json.loads(buf):
        for u in d['utterances']:
            t=u['text']
            key=norm(t)
            if u['speaker']!='USER' or not 5<=len(t)<=95 or key in seen or key in avoid:continue
            if not re.search(r"\b(?:order|get|need|want|like|add|take|give|have|bring|buy)\b",key):continue
            if not re.search(r'\b(?:a|an|one|two|three|[1-9])\b',key):continue
            if re.search(r'\d{3}|@',key):continue
            for items in CATALOGUES:
                if any(re.search(r'\b'+name+r's?\b',key) for name in items):
                    seen.add(key)
                    yield t,dict(zip('ABC',items))
                    break
            if len(seen)==120:return

def freeze(folder,directory,tag):
    rows=list(inputs(folder))
    cache=generate(directory,(p for t,l in rows for p,_ in variants(t,l)))
    with open('results/'+tag+'-food2.jsonl','x') as f:
        for i,(t,l) in enumerate(rows):
            votes=audit(t,l,cache)
            args=t,l,dict.fromkeys(l,'?'),dict.fromkeys(l,0)
            cmd,why=decision(*args,order_mode=True,model=lambda t,l:votes)
            print(json.dumps(dict(i=i,sha=h(t),labels=l,votes=votes,cmd=cmd,why=why)),file=f)
if __name__=='__main__':freeze(Path(sys.argv[1]),*sys.argv[2:])
