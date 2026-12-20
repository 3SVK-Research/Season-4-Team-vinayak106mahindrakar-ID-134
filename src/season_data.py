"""Counterfactual catalogue benchmark. The labels are specified by the author,
independently of the parser. Run from src with Python >=3.10."""
import json,csv,random,itertools,hashlib
from pathlib import Path
from generate import RULE
from evaluate import inspect_result,load_rows
from replay import replay
HEADER=RULE+' Counts are whole packs. Pack sizes are in g or ml. Convert measures exactly. If size is unknown, incompatible, or fractional packs would be needed, ask. Never round.'
langs=['en','hi','mr','mix']
train_names=[
 ['milk','soy milk','cream','flour','rice','wheat flour'],
 ['दूध','सोया दूध','तेल','आटा','चावल','चीनी'],
 ['दूध','सोया दूध','तेल','पीठ','तांदूळ','साखर'],
 ['doodh','soy doodh','tel','atta','chawal','cheeni']]
test_names=[
 ['nectar','apple nectar','syrup','oats','rolled oats','cocoa'],
 ['रस','सेब का रस','शरबत','दाल','मूंग दाल','बेसन'],
 ['रस','सफरचंदाचा रस','सरबत','डाळ','मूग डाळ','बेसन'],
 ['juice','apple juice','squash','dal','moong dal','besan']]
def record(lang,names,sizes,cart,text,command,group,kind,side,perm):
    ids='ABC'
    labels={k:names[i] for k,i in zip(ids,perm)}
    packs={k:sizes[i] for k,i in zip(ids,perm)}
    counts={k:cart[i] for k,i in zip(ids,perm)}
    basket=', '.join(f'{k}={labels[k]} ({counts[k]})' for k in ids)
    spec=', '.join(f'{k}={packs[k]}' for k in ids)
    prompt=f'{HEADER}\nCart: {basket}\nPacks: {spec}\nCustomer: {text}'
    if command is None: act=['ask']
    else:
        op,target,value=command
        act=[op,ids[perm.index(target)],value]
    program=[[act]]
    status,final,_=replay(counts,program)
    assert (status=='ask')==(command is None)
    r=dict(prompt=prompt,completion=json.dumps(program,separators=(',',':')),cart=counts,final=final,status=status,
        labels=labels,packs=packs,lang=lang,kind=kind,scenario=group,side=side,pair=group+'-'+''.join(map(str,perm)))
    assert inspect_result(r,r['completion'])['state']
    return r
def training():
    rng=random.Random(134)
    rows=[]
    for j,lang in enumerate(langs):
        for t in range(400):
            d=t%2
            names=train_names[j][d*3:d*3+3]
            unit=['ml','g'][d]
            a=rng.randrange(3)
            n=rng.choice([1,2,3,4])
            quantity=n*1000
            op=rng.choice(['set','add'])
            name=names[a]
            u=rng.choice([['L','लीटर','लिटर','litre'][j], 'l']) if not d else rng.choice(['kg','किलो'] if j in (1,2) else ['kg','kilo'])
            v=rng.choice([f'{n} {u}',f'{quantity}{unit}'])
            fmt=([f'add {v} of {name}',f'{name} {v} और डालो',f'{name} {v} वाढवा',f'{name} {v} aur add karo'] if op=='add' else
                [f'set {name} to {v}',f'{name} कुल {v} रखो',f'{name} एकूण {v} ठेवा',f'{name} total {v} rakho'])
            perm=rng.sample(range(3),3)
            cart=rng.sample(range(1,18),3)
            sizes=[str(rng.choice([200,250,500,1000]))+unit for _ in names]
            for b,pack in enumerate([rng.choice([200,250,500]),1000,rng.choice([None,750 if n!=3 else 700,600 if n!=3 else 800])]):
                sizes[a]=str(pack)+unit if pack else '?'
                cmd=(op,a,quantity//pack) if pack and quantity%pack==0 else None
                rows.append(record(lang,names,sizes,cart,fmt[j],cmd,f'train-{j}-{t}','measure',b,perm))
            count=[f'add {n} packs of {name}',f'{name} के {n} पैकेट और डालो',f'{name} आणखी {n} पाकिटे वाढवा',f'{name} {n} pack aur add karo'][j]
            rows.append(record(lang,names,sizes,cart,count,('add',a,n),f'train-{j}-{t}','count',3,perm))
            target=rng.choice(['?','absent','set'])
            msg=[f'keep {n} packs of {name}',f'{name} के {n} पैकेट रखो',f'{name} {n} पाकिटे ठेवा',f'{name} {n} pack rakho'][j]
            if target=='absent': msg=msg.replace(name,['tea','चाय','चहा','chai'][j])
            if target=='?': msg=[f'add {v}',f'{v} और डालो',f'{v} वाढवा',f'{v} add karo'][j]
            rows.append(record(lang,names,sizes,cart,msg,('set',a,n) if target=='set' else None,f'train-{j}-{t}','control',4,perm))
    return rows
def write(name,rows):
    dst=Path('data',name+'.jsonl')
    assert len(set(r['prompt'] for r in rows))==len(rows)
    dst.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    print(name,len(rows),hashlib.sha256(dst.read_bytes()).hexdigest())
if __name__=='__main__':
    train=training()
    write('packtrain',train)
    with open('data/packtrain.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['prompt','completion'],extrasaction='ignore')
        w.writeheader()
        w.writerows(train)
