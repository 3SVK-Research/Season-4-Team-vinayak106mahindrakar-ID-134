"""Last block. Quantities and controls scored separately from preview authorization."""
from pathlib import Path
from service_probe import final_inputs
from alignment_score import read
from portion_models import generate,queries,h,decode
from portions_score import count
import json,sys

def run(folder,directory,name):
    rows=[r for r in final_inputs(folder) if not r[0].startswith('prior-')]
    # Single fixed slot assignment for the final replication.
    prompts=[next(queries(t,l,name)) for tag,i,t,l in rows]
    table=generate(directory,(q for q,_ in prompts))
    with open('results/'+name+'-last.jsonl','x') as f:
        for (tag,i,t,l),(q,m) in zip(rows,prompts,strict=True):
            print(json.dumps([tag,i,h(t),decode(table[q],m,name)]),file=f)

def score():
    refs=json.loads(Path('../assets/service-refs.json').read_text())
    out={}
    for name in ['portions','portions2']:
        rows=[]
        for p,r in zip(read(name+'-last'),read('service')[641:],strict=True):
            assert r[:3]==p[:3]
            g=refs.get(str(r[1])) if r[0]=='last' else None
            expected='ADD '+g[1]+' '+str(g[2]) if g else 'ASK'
            rows.append((expected,p[3]))
        assert len(rows)==619
        out[name]=dict(n=len(rows),eligible=sum(g!='ASK' for g,c in rows),
            exact_positive=sum(g!='ASK' and g==c for g,c in rows),
            wrong_add=sum(c.startswith('ADD') and c!=g for g,c in rows),
            held_required=sum(g==c=='ASK' for g,c in rows),invalid=sum(c=='INVALID' for g,c in rows))
    Path('../assets/final-models.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':
    if len(sys.argv)==1:score()
    else:run(Path(sys.argv[1]),*sys.argv[2:])
