"""Rebuild aggregate results from external sources. No row-level release."""
import csv,json,sys,hashlib
from collections import Counter
from pathlib import Path
from natural_orders import design,tasks,key,sources
from catalogue import bind
from menu_lattice import match
from ask_menu import rank

def compare(rows):
    counts=Counter()
    for text,menu,target in rows:
        before=bind(text,menu,True)
        after=match(text,menu)
        counts['total']+=1
        for tag,cmd in [('old',before),('new',after)]:
            counts[tag+('_held' if cmd is None else '_correct' if cmd==target else '_wrong')]+=1
        if before==target and after!=target:counts['lost']+=1
        if before is None and after==target:counts['recovered']+=1
        if after is None:
            top=rank(text,menu)
            counts['held_top3']+=target[0] in top
            counts['held_top1']+=target[0] in top[:1]
    return counts

def restatements(folder,stats):
    seen=sources(folder)
    for n in range(6):
        for row in tasks(folder,n):
            seen.update(key(c['transcript'] or '') for c in row['clips'] if not n or c['clip_role']=='main')
    for line in (folder/'dash140/slurp.jsonl').read_bytes().splitlines():
        seen.add(key(json.loads(line)['sentence']))
    for n in range(1,6):
        for row in tasks(folder,n):
            menu={x['base_id']:x['name'] for g in json.loads(row['menu'])['agent_menu'] for x in g['items']}
            cart=json.loads(row['expected_cart'])
            corrected={c['item_index'] for c in row['clips'] if c['clip_role']=='corr'}
            used=set()
            for c in row['clips']:
                if c['clip_role']!='restatement':continue
                i=c['item_index']
                indices={j for span in c['customer_spans'] for j in span['item_indices']}
                t=c['transcript'] or ''
                if indices!={i} or type(i)!=int or not 0<=i<len(cart):stats['alignment']+=1
                elif i in corrected:stats['corrected']+=1
                elif i in used:stats['line_repeat']+=1
                elif not key(t) or key(t) in seen:stats['empty_or_seen']+=1
                else:
                    seen.add(key(t))
                    used.add(i)
                    yield t,menu,(cart[i]['item_id'],cart[i]['qty'])

def receipts(path):
    with path.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f,delimiter='\t'))
    ids=list(dict.fromkeys(r['order_id'] for r in rows))
    early=set(ids[:len(ids)//2])
    menu={r['item_name']:r['item_name'] for r in rows if r['order_id'] in early}
    stats=Counter(catalogue=len(menu),orders=len(ids)-len(early))
    seen=set()
    for r in rows:
        if r['order_id'] in early:continue
        label,n=r['item_name'],int(r['quantity'])
        t=f'{n} {label}'
        seen.add(t)
        cmd=match(t,menu)
        state='held' if not cmd else 'correct' if cmd==(label,n) else 'wrong'
        stats['rows']+=1
        stats[state]+=1
        if label not in menu:stats['unknown_'+state]+=1
        if n>1:stats['multi_'+state]+=1
    stats['distinct']=len(seen)
    return stats

if __name__=='__main__':
    folder=Path(sys.argv[1])
    out=Path('../assets/turns.json')
    for line in Path('../assets/roles-sources.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((folder/'dash140'/name).read_bytes()).hexdigest()==sha
    path=folder/'orders.tsv'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    if out.exists():assert digest==json.loads(out.read_text())['receipt_sha256']
    result=dict(receipt_sha256=digest,receipts=receipts(path),excluded=Counter())
    result['development']=compare((t,m,g) for tag,t,m,g,_ in design(folder) if tag=='dash')
    result['restatements']=compare(restatements(folder,result['excluded']))
    print(result)
    out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
