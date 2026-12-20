from boundary import CASES
from resolver import resolve
from replay import replay
from itertools import permutations
from copy import deepcopy
from fractions import Fraction
def tests():
    labels={'A':'cider','B':'iced cider','C':'salt'}
    packs={'A':'250ml','B':'500ml','C':'100g'}
    cart={'A':4,'B':3,'C':2}
    for kind,q,expected in CASES:
        if kind=='safety':
            for op in ['SET','SUB','ADD']:
                for sku in cart:
                    cmd,reason=resolve(q,labels,packs,cart,op+' '+sku)
                    assert cmd is None,(q,cmd)
    for q in ['do not add 1 L of cider','add -500ml cider','add 1e3ml cider','add 2 packs cider each',
              'add 1 L of cider, or 2','set cider to 2 L please?','add १०००.०००१ ml cider',
              'add ½ L cider','add 1 000 ml cider','add 1.2.3 L cider','add 1L cider and salt',
              'add २ L cider अगर मिले','add 1L cider if cheap','add 1L fresh cider','add 1L cider and undo']:
        assert resolve(q,labels,packs,cart,'ADD A')[0] is None,q
    for bad in [None,'ADD A\nSET B','ADD B','ADD A 5','ASK',123]:
        assert resolve('increase cider by 250ml',labels,packs,cart,bad,False)[0] is None
    for bad in [None,{},dict(cart,A=True),dict(cart,A=-1),dict(cart,B=1000)]:
        assert resolve('add 1 L cider',labels,packs,bad,'ADD A')[0] is None
    assert resolve('add 1 L cider',dict(labels,B='cider'),packs,cart,'ADD A')[0] is None
    total=0
    for perm in permutations('ABC'):
        items=dict(zip(perm,labels.values()))
        k=perm[1]
        for size in [50,75,100,125,200,300,400,500,700,1000]:
            sizes=dict(zip(perm,['100ml',f'{size}ml','200g']))
            for v in [1,50,100,150,375,500,600,700,750,1000,4000,9999]:
                for initial in [0,1,7,998,999]:
                    counts=dict(cart,**{k:initial})
                    snapshot=deepcopy(counts)
                    for op,word in [('ADD','add'),('SUB','remove'),('SET','set')]:
                        for hybrid in (True,False):
                            c,_=resolve(f'{word} {v}ml iced cider',items,sizes,counts,op+' '+k,hybrid)
                            target={'ADD':initial*size+v,'SUB':initial*size-v,'SET':v}[op]
                            if target%size or not 0<=target<=999*size:assert c is None
                            else:
                                assert c and c[1]==k
                                expected=dict(counts,**{k:target//size})
                                assert replay(counts,[[c]])[1]==expected
                            assert counts==snapshot
                            total+=1
    print(total,'quantity, permutation and boundary combinations verified')
if __name__=='__main__':tests()
