"""Build a self-contained, offline evidence browser from the scored files."""
import json,csv
from pathlib import Path
from evaluate import load_rows
rows=load_rows('data/pack.jsonl')
models={'4B':'pack4','2B':'pack3'}
if Path('results/new2-pack.metrics.json').exists():models['Pack 2B']='new2'
if Path('results/new4-pack.metrics.json').exists():models['Pack 4B']='new4'
runs={k:load_rows(f'results/{v}-pack.jsonl') for k,v in models.items()}
for k,run in runs.items():
    assert len(run)==960 and all(r['prompt']==x['prompt'] for r,x in zip(rows,run))
report=json.load(open('../assets/report.json'))
cases=[]
for i,r in enumerate(rows):
    cases.append(dict(q=r['prompt'].split('Customer: ')[-1],items=r['labels'],sizes=r['packs'],cart=r['cart'],
        answer=r['completion'],kind=r['kind'],lang=r['lang'],raw={k:v[i]['output'] for k,v in runs.items()},policies={}))
with open('../assets/decisions.csv',newline='') as f:
    for x in csv.DictReader(f):
        c=cases[int(x['line'])-1]
        c['reason']=x['reason']
        c['policies'][x['policy']]=[json.loads(x['command']),int(x['correct'])]
assert all(len(c['policies'])==len(report) for c in cases)
bundle=json.dumps([report,cases],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
Path('../assets/compare.html').write_text(Path('compare134.template').read_text().replace('/*DATA*/',bundle))
