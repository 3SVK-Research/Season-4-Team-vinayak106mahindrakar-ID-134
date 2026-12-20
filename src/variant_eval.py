"""Same tests and prompts for each hosted adapter. Release only aggregates."""
from pathlib import Path
import sys,json,csv
from collections import Counter
from bridge_eval import generate
from turn_guard import resolve,variants,rank
from turns_study import design,restatements
from natural_orders import key
from train_portions import prompt

def probes():
    # Identical wording on a unique, ambiguous, missing or explicitly resolved menu.
    for item,a,b in [('rooibos','Hot','Iced'),('chamomile','Hot','Iced'),
                     ('matcha spritz','Small','Large'),('peach slush','Small','Large'),
                     ('tofu scramble','Mild','Spicy'),('miso broth','Mild','Spicy')]:
        for n in (1,2,5,7):
            for lead in ['Could we have ','Please bring ','Let me get ']:
                t=lead+str(n)+' '+item
                x,y=item+' ('+a+')',item+' ('+b+')'
                for tag,names,request,g in [
                    ('unique',[item,'plum tart','toast'],t,(0,n)),
                    ('ambiguous',[x,'plum tart',y],t,None),
                    ('missing',[x,'plum tart','toast'],t+' '+b,None),
                    ('specified',[x,'plum tart',y],t+' '+b,(2,n)),
                    ('conditional',[item,'plum tart','toast'],'Maybe '+t,None)]:
                    yield tag,request,names,g

def cases(folder):
    for tag,rows in [('main',((t,m,g) for label,t,m,g,_ in design(folder) if label=='dash')),
                     ('restated',restatements(folder,Counter()))]:
        for t,m,g in rows:
            keys=list(dict.fromkeys(variants(t,m)+rank(t,m)+sorted(m)))[:3]
            assert len(keys)==3
            group=tag+('_held' if not resolve(t,m) else '_matched')
            yield group,t,[m[k] for k in keys],(keys.index(g[0]) if g[0] in keys else -1,g[1])
    yield from probes()

def questions(t,names):
    for shift in range(3):
        order=[(i+shift)%3 for i in range(3)]
        yield prompt(t,dict(zip('ABC',[names[i] for i in order]))),order

def decode(y,order):
    import re
    if y=='ASK':return None
    m=re.fullmatch(r'ADD ([ABC]) ([1-9][0-9]{0,2})',y)
    return (order['ABC'.index(m[1])],int(m[2])) if m else 'invalid'

def evaluate(folder,directory,model):
    rows=list(cases(folder))
    training=set()
    for source in ('roles','variants','portions'):
        with open('data/'+source+'.csv',newline='') as f:
            training.update(key(line['prompt'].split('Customer: ')[-1]) for line in csv.DictReader(f))
    table=generate(directory,(p for tag,t,names,g in rows for p,_ in questions(t,names)))
    results={}
    for tag,t,names,g in rows:
        c=results.setdefault(tag,Counter())
        c['rows']+=1
        c['text_seen']+=key(t) in training
        c['outside']+=bool(g and g[0]<0)
        votes=[decode(table[p],order) for p,order in questions(t,names)]
        for prefix,y in [('first',votes[0]),('stable',votes[0] if len(set(votes))==1 else None)]:
            outcome='invalid' if y=='invalid' else 'held' if y is None else 'correct' if y==g else 'wrong'
            c[prefix+'_'+outcome]+=1
        c['disagreement']+=len(set(votes))!=1
    Path('../assets/'+model+'-turns.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
    print(results['main_held'],results['restated_held'])
if __name__=='__main__':evaluate(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
