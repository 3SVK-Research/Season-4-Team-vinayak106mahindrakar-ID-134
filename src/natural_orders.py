"""Aggregate only. No audio, transcript or DoorDash line records in the output."""
from pathlib import Path
import csv,hashlib,json,sys
from collections import Counter
from catalogue import bind,shortlist
from service_probe import final_inputs,excluded,inputs2,key
from train_portions import prompt
from bridge_eval import h

FOOD='pizza burger sandwich fries sushi curry pasta salad coffee tea chicken burrito taco rice noodles kebab soup hot_dog lasagna cake'.split()
MENU={x:x.replace('_',' ') for x in FOOD}
def sources(folder):
    seen=excluded(folder)
    seen.update(key(r[2]) for r in inputs2(folder))
    seen.update(key(r[2]) for r in final_inputs(folder))
    for name in ['roles','arithmetic','packtrain']:
        with open('data/'+name+'.csv',newline='') as f:
            for row in csv.DictReader(f):
                if 'prompt' in row:seen.add(key(row['prompt'].split('Customer: ')[-1]))
    return seen

def tasks(folder,n):
    import pyarrow.parquet as pq
    for batch in pq.ParquetFile(folder/'dash140'/(str(n)+'.parquet')).iter_batches(batch_size=4,
           columns=['expected_cart','menu','clips']):
        yield from batch.to_pylist()

def design(folder):
    seen=sources(folder)
    for row in tasks(folder,0):
        seen.update(key(c['transcript'] or '') for c in row['clips'])
    for line in (folder/'dash140/slurp.jsonl').read_bytes().splitlines():
        r=json.loads(line)
        if r['scenario']!='takeaway':continue
        t=r['sentence']
        if not key(t) or key(t) in seen:continue
        seen.add(key(t))
        yield 'slurp',t,MENU,None,None
    for n in range(1,6):
        for row in tasks(folder,n):
            yield 'tasks',None,None,None,None
            products=[x for g in json.loads(row['menu'])['agent_menu'] for x in g['items']]
            menu={x['base_id']:x['name'] for x in products}
            options={x['base_id'] for x in products if x.get('option_groups')}
            cart=json.loads(row['expected_cart'])
            corrected={c['item_index'] for c in row['clips'] if c['clip_role']=='corr'}
            used=set()
            for c in row['clips']:
                if c['clip_role']!='main':continue
                indices={i for span in c['customer_spans'] for i in span['item_indices']}
                t=c['transcript'] or ''
                if len(indices)!=1:why='not_single'
                else:
                    i=next(iter(indices))
                    if i in corrected:why='correction'
                    elif type(i)!=int or not 0<=i<len(cart):why='bad_reference'
                    elif i in used:why='same_line'
                    elif not key(t) or key(t) in seen:why='repeat_or_empty'
                    else:
                        used.add(i)
                        seen.add(key(t))
                        x=cart[i]
                        yield 'dash',t,menu,(x['item_id'],x['qty']),(options,bool(x.get('options')))
                        continue
                yield why,None,None,None,None

def score(folder,blind=False):
    from alignment_score import count
    for line in Path('../assets/roles-sources.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((folder/'dash140'/name).read_bytes()).hexdigest()==sha
    stats=Counter()
    slurp=[]
    for tag,t,m,g,options in design(folder):
        stats[tag]+=1
        if not t:continue
        cmd=bind(t,m,tag=='dash')
        if tag=='slurp':
            slurp.append([h(t),list(cmd) if cmd else None])
            continue
        stats['ref_no_selections']+=int(not options[1])
        stats['ref_qty_gt_one']+=int(g[1]>1)
        stats['no_option_product']+=int(g[0] not in options[0] and not options[1])
        if cmd:
            stats['line_correct' if cmd==g else 'line_wrong']+=1
            if cmd[0] not in options[0]:
                stats['complete_correct' if cmd==g and not options[1] else 'complete_wrong']+=1
        else:stats['held']+=1
    if blind:
        Path('results/slurp-lock.json').write_text(json.dumps(slurp,indent=2)+'\n')
        print(len(slurp),'predictions locked')
        return
    assert json.loads(Path('results/slurp-lock.json').read_text())==slurp
    refs=json.loads(Path('../assets/slurp-refs.json').read_text())
    out=dict(dash=stats,slurp=count([(refs.get(str(i)),r[1]) for i,r in enumerate(slurp)]))
    print(out)
    Path('../assets/natural-summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':score(Path(sys.argv[1]),'--blind' in sys.argv)
