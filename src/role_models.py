"""Diagnostic only. Keep raw source data local and export aggregate measures."""
from collections import Counter
import json,sys,re
from natural_orders import design,shortlist,final_inputs,Path,prompt,h
from bridge_eval import generate
from portion_models import decode

def examples(folder):
    refs=json.loads(Path('../assets/service-refs.json').read_text())
    for tag,i,t,l in final_inputs(folder):
        if tag.startswith('prior-'):continue
        g=refs.get(str(i)) if tag=='last' else None
        yield tag,t,l,None if not g else (g[1],g[2])
    for tag,t,menu,g,opts in design(folder):
        if not t:continue
        ids=shortlist(t,menu)
        labels=dict(zip('ABC',[menu[k] for k in ids]))
        yield tag,t,labels,None if not g else ('ABC'[ids.index(g[0])] if g[0] in ids else 'outside',g[1])

def evaluate(folder,model,name,adapter=None):
    rows=list(examples(folder))
    table=generate(model,(prompt(t,l) for _,t,l,g in rows),adapter)
    totals={}
    for tag,t,l,g in rows:
        y=decode(table[prompt(t,l)],dict(zip('ABC','ABC')),'portions')
        ref='ADD '+g[0]+' '+str(g[1]) if g else 'ASK'
        c=totals.setdefault(tag,Counter())
        c.update(n=1,eligible=int(bool(g)),outside=int(bool(g) and g[0]=='outside'),served=int(bool(g) and ref==y),
                 wrong=int(y.startswith('ADD') and ref!=y),invalid=int(y=='INVALID'),held=int(y=='ASK'))
    print(totals)
    Path('../assets/'+name+'-diagnostic.json').write_text(json.dumps(totals,indent=2)+'\n')
if __name__=='__main__':evaluate(Path(sys.argv[1]),*sys.argv[2:])
