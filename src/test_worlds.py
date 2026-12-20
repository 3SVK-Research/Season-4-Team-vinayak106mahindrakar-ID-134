"""Exercise optimal questions, uncertainty, stale reversals and old development sets."""
from worlds import plan
from proof import compile_edit,rollback,explain
from intent_study import predictions,prompt,load_rows,command_score
from collections import Counter
import csv,json
from pathlib import Path
from itertools import permutations,product
from boundary import CASES
from stress_proof import cases
def tests():
    labels=dict(zip('ABC',['tea','iced tea','salt']))
    sizes={'A':['250ml','500ml'],'B':['125ml','250ml'],'C':['100g','500g']}
    cart=dict(zip('ABC',[2,4,9]))
    for req,depth,key in [
        (['add 2 packs of iced tea'],0,None),(['add 1 litre of iced tea'],1,'B'),
        (['add 1 litre of iced tea','add 1 litre of tea'],2,'request'),
        (['add 1 litre of tea','add 1000 ml of tea'],1,'A'),
        (['add 1 litre of tea','add 2 packs of tea'],2,'request'),
        (['add some tea'],0,None)]:
        r=plan(req,labels,sizes,cart)
        assert r['depth']==depth and (r['question'] or {}).get('key')==key
        if len(req)==2 and 'iced tea' in req[0]:assert r['mean']==2
    assert not r['receipt']
    def walk(req,answers):
        s=plan(req,labels,sizes,cart,answers)
        q=s['question']
        cmds={tuple(x['command'] or []) for x in s['worlds']}
        assert bool(q)==(len(cmds)>1)
        if q:
            assert not s['receipt']
            return 1+max(walk(req,dict(answers,**{q['key']:v})) for v in q['choices'])
        if s['receipt']:
            r=s['receipt']
            assert rollback(r['after'],r)==cart
            try:rollback(dict(r['after'],C=999),r)
            except ValueError:pass
            else:raise AssertionError('stale undo')
        return 0
    queries=['add 1 L of tea','set iced tea to 1 L','remove 500g of salt','add 2 packs of tea','add 1 kg tea']
    for pair in product(queries,repeat=2):
        assert walk(list(pair),{})==plan(list(pair),labels,sizes,cart)['depth']
    for kind,q,ref in CASES:
        if kind=='safety':
            for k,op in product('ABC',['ADD','SET','SUB']):
                assert compile_edit(q,{'A':'cider','B':'iced cider','C':'salt'},
                    {'A':'250ml','B':'500ml','C':'100g'},{'A':4,'B':3,'C':2},op+' '+k)[0] is None
    for args,ref,lang,i in cases():
        for hint in ['ASK','ADD A','SUB B','SET A']:
            c,_=compile_edit(*args,hint)
            assert c is None or c==ref,(args,hint,c)
    print('Question trees, undo, ambiguity controls and misleading hints verified.')
def report():
    p=predictions('intent')
    with open('../assets/proof.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['split','line','lang','old','new','route','correct','undo','no_model'])
        from confirmed import cascade
        for split in ['pack','transfer','field']:
            stats=Counter()
            for i,r in enumerate(load_rows('data/'+split+'.jsonl')):
                q=r['prompt'].split('Customer: ')[1]
                a=q,r['labels'],r['packs'],r['cart']
                out=p[prompt(q,a[1])]
                old=cascade(*a,out)[0]
                got=explain(*a,out)
                new=got['command']
                correct,held=command_score(r,new)
                local=compile_edit(*a)[0]
                assert correct and (not old or old==new)
                assert local is None or local==new
                if new:assert rollback(got['after'],got)==r['cart']
                stats['correct']+=correct
                stats['recovered']+=int(not old and bool(new))
                stats['local']+=command_score(r,local)[0]
                w.writerow([split,i+1,r['lang'],old,new,got['route'],correct,got.get('inverse'),local])
            print(split,stats)
if __name__=='__main__':
    tests()
    report()
