"""Post-training transfer probe. All examples are actionable.
Four pack sizes cross each amount. No model or parser changes after these runs.
"""
from season_data import record,write,load_rows
import random
from collections import Counter
import json,sys,csv
from pathlib import Path
from pack_policy import decide
from guarded_preview import propose
from evaluate import inspect_result
from replay import replay

def make():
    rng=random.Random(245)
    rows=[]
    for j,(lang,items) in enumerate([
        ('en',['tonic','cherry tonic','ginger tonic','millet','brown millet','red millet']),
        ('hi',['शहद','नीम शहद','वन शहद','सूजी','मोटी सूजी','बारीक सूजी']),
        ('mr',['ताक','मसाला ताक','साधे ताक','रवा','जाड रवा','बारीक रवा']),
        ('mix',['soda','lime soda','orange soda','poha','thin poha','red poha'])]):
        for dim in (0,1):
            names=items[dim*3:dim*3+3]
            unit=('ml','g')[dim]
            for amount in (1000,2000):
                for mode in ('add','set'):
                    for alt in (0,1):
                        target=rng.randrange(3)
                        name=names[target]
                        perm=rng.sample(range(3),3)
                        counts=rng.sample([3,7,9,11,13],3)
                        big=[['L','लीटर','लिटर','litre'],['kg','किलो','किलो','kg']][dim][j]
                        v=f'{amount//1000} {big}'
                        if mode=='add':
                            prompt=([f'add {v} of {name}',f'{name} {v} और डालो',f'{name} {v} वाढवा',f'{name} {v} aur add karo'],
                                    [f'Please top up {name} by {v}',f'{name} {v} और बढ़ाइए',f'{name} आणखी {v} वाढवा',f'{name} {v} aur badhao'])[alt][j]
                        else:
                            prompt=([f'set {name} to {v}',f'{name} कुल {v} रखो',f'{name} एकूण {v} ठेवा',f'{name} total {v} rakho'],
                                    [f'Bring {name} to {v}',f'{name} सिर्फ {v} रखिए',f'{name} फक्त {v} ठेवा',f'{name} ka total {v} karo'])[alt][j]
                        for regime,sizes in [('familiar',[500,250]),('novel',[125,100])]:
                            for side,size in enumerate(sizes):
                                packs=['300'+unit,'350'+unit,'750'+unit]
                                packs[target]=str(size)+unit
                                n={1000:[2,4,8,10],2000:[4,8,16,20]}[amount][[500,250,125,100].index(size)]
                                assert n*size==amount
                                group=f'{lang}-{dim}-{amount}-{mode}-{alt}-{regime}'
                                r=record(lang,names,packs,counts,prompt,(mode,target,n),group,regime,side,perm)
                                r['wording']='paraphrase' if alt else 'training style'
                                rows.append(r)
    assert len(rows)==256
    seen={r['prompt'] for s in ['packtrain','pack','curriculum','v3'] for r in load_rows(f'data/{s}.jsonl')}
    assert not seen.intersection(x['prompt'] for x in rows)
    write('transfer',rows)

def score():
    rows=load_rows('data/transfer.jsonl')
    d=[]
    for model in ['pack3','pack4','new2','catalogue','revised']:
        outputs=load_rows(f'results/{model}-transfer.jsonl') if model not in ('catalogue','revised') else [None]*len(rows)
        for i,(r,p) in enumerate(zip(rows,outputs,strict=True)):
            if p is not None:
                assert r['prompt']==p['prompt']
                m=inspect_result(r,p['output'])
                state,held=m['state'],m['ask'] or not m['valid']
            else:
                fn=decide if model=='catalogue' else propose
                cmd,_=fn(r['prompt'].split('Customer: ')[1],r['labels'],r['packs'],r['cart'])
                held=cmd is None
                state=not held and replay(r['cart'],[[cmd]])[1]==r['final']
            d.append(dict(model=model,line=i+1,pair=r['pair'],regime=r['kind'],wording=r['wording'],
                          correct=int(state),held=int(held)))
    with open('../assets/transfer.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=d[0]);w.writeheader();w.writerows(d)
    for m in dict.fromkeys(x['model'] for x in d):
        for regime in ['familiar','novel']:
            sub=[x for x in d if x['model']==m and x['regime']==regime]
            assert len(sub)==128
            print(m,regime,'correct',sum(x['correct'] for x in sub),'both',sum(x['correct']*y['correct'] for x,y in zip(sub[::2],sub[1::2])),
                  'held',sum(x['held'] for x in sub))
if __name__=='__main__':
    if sys.argv[1]=='make':make()
    elif sys.argv[1]=='score':score()
