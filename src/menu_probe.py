"""Secondary external probe. Menu vocabulary induced only from the first half."""
import json,sys,csv,re,hashlib
from pathlib import Path
from pack_policy import norm
from bridge_eval import h,generate,variants,audit,decision,load_rows
from bridge_cases import cases
def items(u):
    return [s for s in u.get('segments',[]) if any(a['name']=='food_order.name.item' for a in s.get('annotations',[]))]
def inputs(folder):
    data=json.loads((folder/'food-ordering.json').read_bytes())
    half=len(data)//2
    first=data[:half]
    prior={h(norm(x['text'])) for r in first for x in r['utterances']}
    prior.update(h(norm(a[0])) for s,a,g in cases(folder))
    prior.update(x['sha'] for x in load_rows('results/bridge4-food2.jsonl'))
    with open('data/bridge.csv',newline='') as f:prior.update(h(norm(r['prompt'].split('Customer: ')[1])) for r in csv.DictReader(f))
    menu=sorted({norm(s['text']) for r in first for u in r['utterances'] for s in items(u)
                 if 3<=len(s['text'])<=35 and re.fullmatch('[a-zA-Z ]+',s['text']) and not re.match(r'^(a|the|an|some|one|two|three) ',norm(s['text']))})
    print('menu size',len(menu))
    for d in data[half:]:
        for u in d['utterances']:
            t=u['text']
            text=norm(t)
            if u['speaker']!='USER' or h(text) in prior or h(t) in prior or not 5<=len(t)<=90:continue
            if not re.search(r'\b(a|an|one|two|three|[1-9])\b',text) or re.search(r'@|\d{3}',text):continue
            # Construct a shortlist using input text only, never test annotations.
            matches=[m for m in menu if ' '+m+' ' in ' '+re.sub(r'[^a-z0-9 ]',' ',text)+' ']
            if not matches:continue
            target=max(matches,key=len)
            distractors=sorted((m for m in menu if m not in text and target not in m and m not in target),
                key=lambda m:(-len(set(m.split())&set(target.split())),h(m+t)))[:2]
            labels=dict(zip('ABC',sorted([target]+distractors)))
            prior.add(h(text))
            yield t,labels
def freeze(folder,directory,tag):
    rows=list(inputs(folder))[:100]
    print('selected',len(rows))
    table=generate(directory,(p for t,l in rows for p,_ in variants(t,l)))
    with open('results/'+tag+'-menu.jsonl','x') as f:
        for i,(t,l) in enumerate(rows):
            votes=audit(t,l,table)
            args=t,l,dict.fromkeys(l,'?'),dict.fromkeys(l,0)
            cmd,why=decision(*args,order_mode=True,model=lambda t,l:votes)
            print(json.dumps(dict(i=i,sha=h(t),votes=votes,cmd=cmd,why=why)),file=f)
if __name__=='__main__':freeze(Path(sys.argv[1]),*sys.argv[2:])
