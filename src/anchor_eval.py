"""Audit only the incremental cases and test previously unscored correction clips."""
from variant_eval import *
from anchored import anchor,supported
from natural_orders import tasks,sources
from turns_study import Counter

def corrections(folder):
    seen=sources(folder)
    for n in range(6):
        for row in tasks(folder,n):
            seen.update(key(c['transcript'] or '') for c in row['clips'] if n==0 or c['clip_role']!='corr')
    for n in range(1,6):
        for row in tasks(folder,n):
            menu={x['base_id']:x['name'] for g in json.loads(row['menu'])['agent_menu'] for x in g['items']}
            cart=json.loads(row['expected_cart'])
            used=set()
            for c in row['clips']:
                i=c['item_index']
                if c['clip_role']!='corr' or c['clip_kind']!='main_corr' or c['clip_source']!='manifest':continue
                if not isinstance(i,int) or not 0<=i<len(cart) or i in used:continue
                if {j for span in c['customer_spans'] for j in span['item_indices']}!={i}:continue
                t=c['transcript'] or ''
                if not key(t) or key(t) in seen:continue
                seen.add(key(t))
                used.add(i)
                yield t,menu,(cart[i]['item_id'],cart[i]['qty'])

def run(folder,directory):
    rows=[]
    for tag,items in [('main',((t,m,g) for lab,t,m,g,_ in design(folder) if lab=='dash')),
                      ('restated',restatements(folder,Counter())),('corrections',corrections(folder))]:
        for t,m,g in items:
            if tag!='corrections' and resolve(t,m):continue
            keys=list(dict.fromkeys(variants(t,m)+rank(t,m)+sorted(m)))[:3]
            trials=list(questions(t,[m[k] for k in keys]))
            rows.append((tag,t,m,g,keys,trials))
    table=generate(directory,(q for *_,trials in rows for q,_ in trials))
    totals={}
    for tag,t,m,g,keys,trials in rows:
        c=totals.setdefault(tag,Counter())
        c['rows']+=1
        votes=[]
        for q,order in trials:
            y=decode(table[q],order)
            votes.append((keys[y[0]],y[1]) if isinstance(y,tuple) else None)
        for label,y in [('full_name',anchor(t,m)),('unanimous',votes[0] if len(set(votes))==1 else None),
                        ('both',supported(t,m,votes))]:
            c[label+('_held' if not y else '_correct' if y==g else '_wrong')]+=1
    print(totals)
    Path('../assets/anchored.json').write_text(json.dumps(totals,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2])
