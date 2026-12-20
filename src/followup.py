"""Score matched observations for the new Adaption run without replacing the primary analysis."""
import json,random,sys,csv
from pathlib import Path
from evaluate import load_rows,inspect_result
from pack_policy import parse,combine,decide
from replay import replay
from collections import defaultdict
from sensitivity import interval
def orders():
    rng=random.Random(134)
    for block in range(80):
        order=rng.randrange(6)
        yield block*12+2*order
        yield block*12+2*order+1
def prepare():
    rows=load_rows('data/pack.jsonl')
    selection=list(orders())
    assert len(selection)==160 and len(set(rows[i]['scenario'] for i in selection))==80
    Path('data/sample134.jsonl').write_text(''.join(json.dumps(rows[i],ensure_ascii=False)+'\n' for i in selection))
def score(split,name):
    assert split in ('sample134','pack')
    ids=list(orders()) if split=='sample134' else list(range(960))
    rows=load_rows('data/'+split+'.jsonl')
    old=load_rows('results/pack3-pack.jsonl')
    ref=load_rows('results/pack4-pack.jsonl')
    new=load_rows(f'results/{name}-{split}.jsonl')
    assert len(ids)==len(new)==len(rows)
    entries=[]
    for row,i,p in zip(rows,ids,new,strict=True):
        assert row['prompt']==old[i]['prompt']==ref[i]['prompt']==p['prompt']
        rule,_=decide(row['prompt'].split('Customer: ')[1],row['labels'],row['packs'],row['cart'])
        for model,x in [('2B V3',old[i]),('4B',ref[i]),(name,p)]:
            m=inspect_result(row,x['output'])
            cmd=parse(x['output'],row['cart'])
            checked=combine(rule,cmd)
            def result(c):
                if c is None:return row['status']=='ask'
                return row['status']=='ok' and replay(row['cart'],[[c]])[1]==row['final']
            entries.append(dict(line=i+1,pair=row['pair'],scenario=row['scenario'],kind=row['kind'],lang=row['lang'],
                 model=model,valid=int(m['valid']),strict=int(m['state']),route=int(result(cmd)),
                 shown=int(bool(cmd)),wrong=int(bool(cmd) and not result(cmd)),checked=int(result(checked)),
                 checked_shown=int(bool(checked)),checked_wrong=int(bool(checked) and not result(checked))))
    report={}
    for model in ['2B V3','4B',name]:
        subset=[x for x in entries if x['model']==model]
        obj={k:sum(x[k] for x in subset) for k in ('strict','valid','route','shown','wrong','checked','checked_shown','checked_wrong')}
        obj['n']=len(rows)
        obj['by_type']={}
        for kind in sorted(set(x['kind'] for x in subset)):
            g=[x for x in subset if x['kind']==kind]
            obj['by_type'][kind]=[sum(x['strict'] for x in g),len(g)]
        obj['strict_pairs']=sum(a['strict']*b['strict'] for a,b in zip(subset[::2],subset[1::2]))
        report[model]=obj
    clusters=defaultdict(list)
    for a,b,c in zip(entries[::3],entries[1::3],entries[2::3],strict=True):
        clusters[a['kind']].append(c['strict']-a['strict'])
    report[name]['strict_95pp_delta_vs_v3']=interval([sum(v)/len(v) for v in clusters.values()])
    dst=Path('../assets')/f'{name}-{split}'
    with dst.with_suffix('.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=entries[0]);w.writeheader();w.writerows(entries)
    dst.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    for k,v in report.items():print(k,{a:b for a,b in v.items() if a!='by_type'})
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:score(*sys.argv[1:])
