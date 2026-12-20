"""Rebuild the independent second-wave references and audit both systems."""
from alignment_probe import *
from portions_score import oracle,count
import hashlib

def read(name):
    return [json.loads(x) for x in Path('results/'+name+'.jsonl').read_text().splitlines()]

def make(folder):
    src=(folder/'PIZZA_dev.json').read_bytes()
    assert hashlib.sha256(src).hexdigest()=='385d86c46ceff0864a5640f0a2c6d681ab04dea98f5bda19a53349130fcdead9'
    refs={}
    for line in src.splitlines():
        r=json.loads(line)
        refs.setdefault(h(r['dev.SRC']),oracle(r['dev.EXR']))
    speech=json.loads(Path('../assets/alignment-refs.json').read_text())
    with open('results/alignment-gold.jsonl','w') as f:
        for (tag,i,t,l),lock in zip(inputs2(folder),read('alignment'),strict=True):
            assert lock==[tag,i,h(t),intake(t,l) if l else pizza(t),order(t,l) if l else sized(t)]
            if tag in ('speech','pizza'):
                gold=speech.get(str(i)) if l else refs[h(t)]
                print(json.dumps([tag,i,h(t),gold]),file=f)

def joined():
    for p,r in zip(read('alignment'),read('portions-gold')+read('alignment-gold'),strict=True):
        tag,i,digest,old,new=p
        assert i==r[1] and digest==r[2] and tag.removeprefix('replay-').removeprefix('dev-')==r[0]
        yield tag,i,digest,r[3],old,new
def score():
    rows=list(joined())
    assert len(rows)==2346
    assert len({r[2] for r in rows[-508:]})==508
    assert not {r[2] for r in rows[:-508]} & {r[2] for r in rows[-508:]}
    out={}
    for split in ('dev-','replay-speech','replay-pizza','speech','pizza'):
        part=[r for r in rows if r[0].startswith(split)]
        out[split]={name:count([(r[3],r[col]) for r in part]) for name,col in [('first',4),('span',5)]}
        for r in part:
            if r[3]!=r[5]:print('miss',split,r[1],r[3],r[5])
    Path('../assets/alignment-summary.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':
    if len(sys.argv)>1:make(Path(sys.argv[1]))
    score()
