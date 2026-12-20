"""First 500 distinct merchandise SKUs per event type. Never distribute customer fields."""
import csv,io,sys,hashlib,zipfile,re
from collections import Counter
from pathlib import Path
from bridge import decision
from proof import compile_edit
from replay import replay

def sample(path):
    from openpyxl import load_workbook
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b'
    with zipfile.ZipFile(path) as z:book=load_workbook(io.BytesIO(z.read('Online Retail.xlsx')),read_only=True,data_only=True)
    seen={'sale':set(),'cancel':set()}
    for idx,(invoice,sku,desc,n,_,price) in enumerate(book.active.iter_rows(min_row=2,max_col=6,values_only=True),2):
        kind='cancel' if str(invoice).upper().startswith('C') else 'sale'
        if len(seen[kind])>=500 or sku in seen[kind]:continue
        if not isinstance(desc,str) or not desc.strip() or not re.fullmatch('[0-9]{5}[A-Za-z]*',str(sku)):continue
        if not price or price<=0 or type(n)!=int or not 1<=abs(n)<=999 or (kind=='cancel')!=(n<0):continue
        seen[kind].add(sku)
        yield idx,kind,desc.strip(),n
        if all(len(v)==500 for v in seen.values()):break
    book.close()
def evaluate(path):
    stats=Counter()
    with open('../assets/retail.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source_line','event','condition','label_sha256','delta','before','expected','previous','observed'])
        for idx,kind,label,n in sample(path):
            key='ABC'[idx%3]
            labels=dict(zip('ABC',['stand','table','box']))
            labels[key]=label
            sizes=dict.fromkeys('ABC','?')
            text=('Add' if n>0 else 'Remove')+f' {abs(n)} units of '
            for scenario in ['valid','bounds','unlisted']:
                cart=dict.fromkeys(labels,0)
                cart[key]=max(0,-n) if scenario!='bounds' else (999 if n>0 else 0)
                t=text+('custom edition ' if scenario=='unlisted' else '')+label
                args=t,labels,sizes,cart
                expected=['add',key,n] if scenario=='valid' else None
                old=compile_edit(*args)[0]
                cmd=decision(*args)[0]
                if cmd:assert replay(cart,[[cmd]])[0]=='ok'
                stats[kind,scenario,'count']+=1
                stats[kind,scenario,'correct']+=int(cmd==expected)
                stats['wrong']+=int(bool(cmd) and cmd!=expected)
                stats['prior']+=int(old==expected)
                w.writerow([idx,kind,scenario,hashlib.sha256(label.encode()).hexdigest(),n,cart[key],expected,old,cmd])
    print(stats)
if __name__=='__main__':evaluate(Path(sys.argv[1]))
