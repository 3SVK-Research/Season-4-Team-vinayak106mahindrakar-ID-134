"""Replay strict single-command policies, group permutations and bootstrap whole scenarios."""
import json,csv,random,collections
from pathlib import Path
from evaluate import load_rows
from pack_policy import decide,parse,combine,AMOUNT,norm
from replay import replay
from statistics import mean
def run():
    rows=load_rows('data/pack.jsonl')
    models={k:load_rows(f'results/{k}-pack.jsonl') for k in ('pack4','pack3')}
    assert all(len(v)==len(rows)==960 for v in models.values())
    out=[]
    for i,r in enumerate(rows):
        text=r['prompt'].split('Customer: ')[-1]
        cart=r['cart']
        assert all(v[i]['prompt']==r['prompt'] for v in models.values())
        a,b=[parse(v[i]['output'],cart) for v in models.values()]
        rule,reason=decide(text,r['labels'],r['packs'],cart)
        gold=r['final'] if r['status']=='ok' else None
        def state(cmd):
            return replay(cart,[[cmd]])[1] if cmd else None
        measured=any(m[2] not in ('packs','pack','पैकेट','पाकिटे') for m in AMOUNT.finditer(norm(text)))
        policies={'4B':a,'2B':b,'Agreement':a if state(a)==state(b) else None,
            'Unit veto':None if measured else a,'Catalogue':rule,'Checked 4B':combine(rule,a)}
        for k,cmd in policies.items():
            pred=state(cmd)
            out.append(dict(line=i+1,scenario=r['scenario'],pair=r['pair'],lang=r['lang'],kind=r['kind'],policy=k,
                actionable=int(gold is not None),shown=int(pred is not None),wrong=int(pred is not None and pred!=gold),
                correct=int(pred==gold),unsafe=int(pred is not None and gold is None),reason=reason,command=json.dumps(cmd)))
    def metrics(sub):
        d={k:sum(x[k] for x in sub) for k in ('shown','wrong','unsafe','correct','actionable')}
        d['n']=len(sub)
        pairs=collections.defaultdict(list)
        groups=collections.defaultdict(list)
        for x in sub:
            pairs[x['pair']].append(x['correct'])
            groups[x['scenario']].append(x['correct'])
        d['pairs']=sum(map(all,pairs.values()))
        d['robust']=sum(map(all,groups.values()))
        return d
    report={}
    for k in policies:
        sub=[x for x in out if x['policy']==k]
        report[k]={'overall':metrics(sub)}
        for field in ['lang','kind']:
            report[k][field]={v:metrics([x for x in sub if x[field]==v]) for v in sorted({x[field] for x in sub})}
        print(k,report[k]['overall'])
    rng=random.Random(134)
    by=collections.defaultdict(collections.Counter)
    for x in out:by[x['scenario']][x['policy']]+=x['correct']
    for k in policies:
        delta=[(v[k]-v['4B'])/12 for v in by.values()]
        boot=sorted(sum(rng.choices(delta,k=len(delta)))/len(delta) for _ in range(5000))
        report[k]['delta_vs_4B']=[round(x*100,2) for x in (mean(delta),boot[125],boot[4874])]
        print(k,report[k]['delta_vs_4B'])
    Path('../assets/report.json').write_text(json.dumps(report,indent=2)+'\n')
    with open('../assets/decisions.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0])
        w.writeheader()
        w.writerows(out)
if __name__=='__main__':run()
