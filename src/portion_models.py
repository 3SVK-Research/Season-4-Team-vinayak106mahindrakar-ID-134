"""Paired 4B model audit. No raw dialogue text or generation logs written."""
from itertools import permutations
from collections import Counter
from alignment_probe import inputs2
from alignment_score import joined,read
from train_portions import prompt as joint
from intent_data import prompt as prior
from bridge_eval import generate,h
from pathlib import Path
import re,sys,json

def queries(text,labels,model):
    for perm in permutations('ABC'):
        mapping=dict(zip('ABC',perm))
        yield (joint if model.startswith('portions') else prior)(text,{k:labels[v] for k,v in mapping.items()}),mapping

def decode(s,m,model):
    if s=='ASK':return s
    match=re.fullmatch(r'ADD ([ABC])'+(r' ([1-9][0-9]{0,2})' if model.startswith('portions') else ''),s)
    if not match:return 'INVALID'
    return 'ADD '+m[match[1]]+s[5:]

def run(folder,directory,model):
    assert model in ('portions','bridge','portions2')
    rows=[(tag,i,t,l) for tag,i,t,l in inputs2(folder) if l]
    data=generate(directory,(q for _,_,t,l in rows for q,m in queries(t,l,model)))
    with open('results/'+model+'-paired.jsonl','x') as f:
        for tag,i,t,l in rows:
            votes=[decode(data[q],m,model) for q,m in queries(t,l,model)]
            print(json.dumps([tag,i,h(t),votes]),file=f)
def score():
    out={}
    for model in ('bridge','portions','portions2'):
        stats={}
        for (tag,i,d,g,old,new),(name,j,digest,votes) in zip((r for r in joined() if 'pizza' not in r[0]),read(model+'-paired'),strict=True):
            assert (tag,i,d)==(name,j,digest) and len(votes)==6
            group='dev' if tag.startswith('dev-') else tag
            target='ADD '+g[1] if g else 'ASK'
            exact=target+' '+str(g[2]) if g and model.startswith('portions') else target
            raw=votes[0]
            slot=' '.join(raw.split()[:2])
            consensus=votes.count(raw)==6
            c=stats.setdefault(group,Counter())
            c.update(n=1,eligible=int(bool(g)),slot=int(slot==target),slot_valid=int(bool(g) and slot==target),
                task_correct=int(raw==exact),valid_correct=int(bool(g) and raw==exact),
                nonask_on_hold=int(not g and raw.startswith('ADD')),invalid=int(raw=='INVALID'),
                same_six=int(consensus),unanimous_wrong_add=int(consensus and raw.startswith('ADD') and raw!=exact),
                corroborated=int(bool(new) and consensus and raw==exact and new==g))
        out[model]=stats
    Path('../assets/portion-models.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':
    if len(sys.argv)==1:score()
    else:run(Path(sys.argv[1]),*sys.argv[2:])
