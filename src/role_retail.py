"""New transaction period. Evaluate counts without exporting customer data."""
from pathlib import Path
from datetime import datetime
from collections import Counter
import csv,hashlib,json,io,re,sys,zipfile
from roles import preview
from service import preview as old
from bridge_eval import h

def sample(path,limit=500):
    from openpyxl import load_workbook
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='572e36277c2390fbfde10664750731e0a86f55e33470d91919085f0408e67bfb'
    with zipfile.ZipFile(path) as z:
        book=load_workbook(io.BytesIO(z.read('online_retail_II.xlsx')),read_only=True,data_only=True)
    with open('../assets/retail.csv',newline='') as f:seen={r['label_sha256'] for r in csv.DictReader(f)}
    rows=[]
    for i,(_,sku,label,n,date,price) in enumerate(book.worksheets[0].iter_rows(min_row=2,max_col=6,values_only=True),2):
        if not isinstance(label,str) or not label.strip() or not re.fullmatch('[0-9]{5}[A-Za-z]*',str(sku)):continue
        if not price or price<=0 or type(n)!=int or not 2<=n<=999 or date>=datetime(2010,12,1):continue
        label=label.strip()
        if h(label) in seen:continue
        seen.add(h(label))
        rows.append((i,label,n))
        if len(rows)==limit:break
    book.close()
    assert len(rows)==limit
    return rows

def run(path,second=False):
    from literal_role import preview as literal
    rows=sample(path,1000)[500:] if second else sample(path)
    base,updated=(preview,literal) if second else (old,preview)
    with open('results/role-replica.jsonl' if second else 'results/role-retail.jsonl','w') as f:
        for j,(idx,x,n) in enumerate(rows):
            labels=dict(zip('ABC',[rows[(j+offset)%500][1] for offset in (0,17,43)]))
            k='ABC'[j%3]
            labels['A'],labels[k]=labels[k],labels['A']
            for i,t in enumerate([f'I would like to add {n} {x}',f"Well, I'd like to get {n} {x}",
                f'{n} orders of the {x}',f'Sure, I wanted to order {n} {x}',
                f'I was thinking {n} orders of {x}',f'I want {x} for {n} people',
                f'If available, add {n} {x}',f'Add {n} {x} per person']):
                print(json.dumps([idx,h(x),n,i,k,base(t,labels),updated(t,labels)]),file=f)
def score(second=False):
    rows=[json.loads(x) for x in Path('results/role-replica.jsonl' if second else 'results/role-retail.jsonl').read_text().splitlines()]
    assert len(rows)==4000 and len({r[1] for r in rows})==500
    out={}
    for col in [5,6]:
        counts=Counter()
        for idx,d,n,i,k,*_ in rows:
            assert 2<=n<=999
        for r in rows:
            cmd=r[col]
            g=['add',r[4],r[2]] if r[3]<4 else None
            counts.update(valid=int(bool(g)),served=int(bool(cmd) and cmd==g),wrong=int(bool(cmd) and cmd!=g),
                missed=int(bool(g) and not cmd),held_required=int(not g and not cmd))
        out[('roles' if col==5 else 'literal') if second else ('original' if col==5 else 'roles')]=counts
    print(out)
    Path('../assets/role-replica.json' if second else '../assets/role-retail.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:run(Path(sys.argv[1]))
    score()
    if len(sys.argv)>1:run(Path(sys.argv[1]),True)
    score(True)
