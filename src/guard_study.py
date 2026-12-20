"""Aggregate guard evaluation. Only restaurant-search negatives are a fresh source here."""
from turns_study import *
from turn_guard import resolve,variants,receipt
from menu_lattice import separate
from natural_orders import MENU

def score(rows):
    c=Counter()
    for t,m,g in rows:
        a=resolve(t,m)
        c['rows']+=1
        if a:
            c['correct' if a==g else 'wrong']+=1
        else:
            c['held']+=1
            options=variants(t,m)
            if options:
                c['variant_questions']+=1
                c['target_in_variants']+=g[0] in options
            choices=options or rank(t,m)
            c['target_in_choices']+=g[0] in choices[:3]
    return c

def pos(path):
    with path.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    ids=list(dict.fromkeys(r['order_id'] for r in rows))
    early=set(ids[:len(ids)//2])
    menu={r['item_name']:r['item_name'] for r in rows if r['order_id'] in early}
    counts=Counter()
    for r in rows:
        if r['order_id'] in early:continue
        k,n=r['item_name'],int(r['quantity'])
        result=receipt(f'{n} {k}',menu)
        counts['correct' if result==(k,n) else 'held' if not result else 'wrong']+=1
    return counts

def search(path):
    texts=path.read_text().strip().split('\n\n')
    counts=Counter()
    for row in texts:
        t=' '.join(line.split()[-1] for line in row.splitlines() if line.strip())
        if not t:continue
        counts['rows']+=1
        counts['matched' if resolve(t,MENU) else 'held']+=1
    return counts

if __name__=='__main__':
    folder=Path(sys.argv[1])
    path=folder/'restauranttest.bio'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    out=Path('../assets/guard.json')
    if out.exists():assert json.loads(out.read_text())['search_sha256']==digest
    result=dict(search_sha256=digest,mit_search=search(path),pos_replay=pos(folder/'orders.tsv'))
    result['development']=score((t,m,g) for tag,t,m,g,_ in design(folder) if tag=='dash')
    result['restatement_replay']=score(restatements(folder,Counter()))
    print(result)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
