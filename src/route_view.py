"""Build a self-contained reviewer for recorded predictions. No external dependencies."""
import json,csv
from pathlib import Path
from evaluate import load_rows
def build():
    models=['pack2','arithmetic','grammar','intent-calculator','lexical-confirmed','cascade']
    data={}
    with open('../assets/routes.csv',newline='') as f:
        for row in csv.DictReader(f):
            m=row['model']
            if m not in models:continue
            s=row['split']
            if s not in data:
                data[s]=[dict(q=r['prompt'].split('Customer: ')[1],l=r['lang'],k=r['kind'],id=r['pair'],
                    items=[[key,r['labels'][key],r['packs'][key],n,r['final'][key]] for key,n in r['cart'].items()],
                    answer=r['completion'],act=r['status']=='ok',p={}) for r in load_rows('data/'+s+'.jsonl')]
            entry=data[s][int(row['line'])-1]
            entry['p'][m]=[int(row['correct']),int(row['held']),row['reason'],row['preview'],row['output']]
    for group in data.values():
        for row in group:assert set(row['p'])==set(models)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    Path('../assets/route-view.html').write_text(Path('route_view.template').read_text().replace('DATA_HERE',payload))
if __name__=='__main__':build()
