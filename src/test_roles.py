"""Check intervention pairs and preserved decisions without downloading source data."""
import csv,json
from pathlib import Path
from itertools import permutations
from roles import preview
from literal_role import preview as product
from test_service import test
from alignment_score import read
from portions_score import count

def verify():
    rows=read('roles-audit')
    with open('../assets/order-comparison.csv',newline='') as f:refs=list(csv.DictReader(f))
    assert len(rows)==len(refs)==1260
    stats={}
    for stage in ('all','last'):
        pairs=[]
        for (tag,i,d,before,after),r in zip(rows,refs,strict=True):
            assert d==r['sha256'] and int(r['index'])==i
            if stage=='last' and tag!='last':continue
            if before!='ASK':assert after==before
            pairs.append(tuple(None if v=='ASK' else v for v in (r['gold'],after)))
        stats[stage]=count(pairs)
        assert stats[stage]['wrong']==stats[stage]['held_valid']==0
    assert stats['last']['served']==8
    assert sum(b=='ASK' and c!='ASK' for _,_,_,b,c in rows)==4
    assert sum(r['block']=='last' and r['gold']=='ASK' and r['portions2'].startswith('ADD') for r in refs)==4
    Path('../assets/roles-replay.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
    a,b=read('role-retail'),read('role-replica')
    assert not set(r[1] for r in a)&set(r[1] for r in b)
    assert len({r[1] for r in a+b})==1000
    for group in (a,b):
        assert all(not r[6] or (r[3]<4 and r[6]==['add',r[4],r[2]]) for r in group)
    # Exercise the upgraded function on every existing generated test as well.
    import test_service
    test_service.preview=preview
    test()
    for layout in permutations(['bun','spicy bun','rice']):
        l=dict(zip('ABC',layout))
        for k,x in l.items():
            for n in (1,2,7,12,999):
                unit='order' if n==1 else 'orders'
                for good in [f'I would like to add {n} {x}',f'Well, I would like to get {n} {x}',f'{n} {unit} of the {x}',f'Sure, I wanted to order {n} {x}']:
                    assert preview(good,l)==['add',k,n]
                    for bad in ['If available, '+good,good+' with salt',good+' per person','Maybe '+good,good+' or soup',good+'?',good+' instead']:
                        assert not preview(bad,l)
                assert not preview(f'I was thinking {n} {unit} of {x}',l)
                assert not preview(f'I would like to order {x} for {n} people',l)
    assert not preview('I want to add one tea',{'A':'tea','B':'Tea','C':'chai'})
    assert product('I wanted to get 5 tea & toast',dict(A='tea & toast',B='egg',C='cereal'))==['add','A',5]
    assert not product('I wanted to get 5 tea & toast',dict(A='tea & toast',B='tea',C='toast'))
    assert not product('I wanted to get 5 tea & toast',dict(A='tea',B='toast',C='juice'))
if __name__=='__main__':verify()
