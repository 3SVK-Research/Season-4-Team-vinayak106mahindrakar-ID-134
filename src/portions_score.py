"""Score the locked statements, keeping development and new utterances separate."""
from portions_probe import *
from portions import SIZES,TOPPINGS
from collections import Counter
import hashlib

def oracle(exr):
    # Parse the reference tree independently of surface word order.
    expr=' '.join(exr.lower().split())
    outer=re.fullmatch(r'\(order \(pizzaorder (.+) \) \)',expr)
    if not outer:return
    body=outer[1]
    parts=re.findall(r'\((number|size|topping) ([a-z0-9_]+) \)',body)
    if ' '.join(f'({k} {v} )' for k,v in parts)!=body:return
    fields=dict(parts)
    if len(parts)!=len(fields) or fields.get('size') not in SIZES:return
    if fields.get('topping') not in (None,*TOPPINGS):return
    q=fields.get('number','')
    if q.isdigit() and 1<=int(q)<=999:return [fields['size'],fields.get('topping'),int(q)]

def make(folder):
    source=(folder/'PIZZA_test.json').read_bytes()
    assert hashlib.sha256(source).hexdigest()=='6ddec2c3299f59d8f0faec437a29f99f53c5964f17c1d0a0554a394fdfad44e6'
    refs={}
    for line in source.splitlines():
        r=json.loads(line)
        refs.setdefault(h(r['test.SRC']),oracle(r['test.EXR']))
    speech=json.loads(Path('../assets/portions-refs.json').read_text())
    frozen=[json.loads(x) for x in Path('results/portions.jsonl').read_text().splitlines()]
    with open('results/portions-gold.jsonl','w') as f:
        for (tag,i,t,l),lock in zip(further(folder),frozen,strict=True):
            cmd=intake(t,l) if l else pizza(t)
            assert lock==[tag,i,h(t),cmd]
            gold=speech.get(str(i)) if l else refs[h(t)]
            print(json.dumps([tag,i,h(t),gold]),file=f)
        for tag,i,t,l,g,c in development(folder):
            print(json.dumps([tag,i,h(t),g,c,intake(t,l)]),file=f)

def count(pairs):
    return dict(n=len(pairs),eligible=sum(bool(g) for g,c in pairs),
        served=sum(bool(g) and g==c for g,c in pairs),
        held_valid=sum(bool(g) and not c for g,c in pairs),
        wrong=sum(bool(c) and c!=g for g,c in pairs),
        held_required=sum(not g and not c for g,c in pairs))
def score():
    frozen=[json.loads(x) for x in Path('results/portions.jsonl').read_text().splitlines()]
    refs=[json.loads(x) for x in Path('results/portions-gold.jsonl').read_text().splitlines()]
    assert len(frozen)==1517 and len(refs)==1838
    assert len({r[2] for r in frozen})==len(frozen)
    assert not {r[2] for r in frozen}.intersection(r[2] for r in refs[1517:])
    out={}
    for tag in ['speech','pizza']:
        pairs=[]
        for p,r in zip(frozen,refs[:1517],strict=True):
            assert p[:3]==r[:3]
            if r[0]==tag:
                pairs.append((r[3],p[3]))
                if r[3]!=p[3]:print('miss',tag,r[1],r[3],p[3])
        out[tag]=count(pairs)
    for i,name in [(4,'old'),(5,'updated')]:
        out[name]=count([(r[3],r[i]) for r in refs[1517:]])
    print(out)
    Path('../assets/portions-summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:make(Path(sys.argv[1]))
    score()
