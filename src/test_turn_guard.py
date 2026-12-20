"""Counterfactual checks. The examples here are authored, never external labels."""
from turn_guard import resolve,inspect,receipt
from itertools import permutations
from menu_lattice import separate

def test():
    for item in ('Latte','Green Tea','Oat Milk Latte','Chocolate Shake','Cappuccino','Mocha'):
        for axis,a,b in [('size','Small','Large'),('temperature','Hot','Iced'),('spice level','Mild','Spicy')]:
            for pairs in permutations([('A',item+' ('+a+')'),('B',item+' ('+b+')'),('C','Potatoes')]):
                menu=dict(pairs)
                for lead in ('','And then ','Um, can I get ','I would like '):
                    for count in range(1,10):
                        bare=f'{lead}{count} {item}'
                        assert resolve(bare,menu) is None
                        q=inspect(bare,menu)
                        assert axis in q['question'] and len(q['choices'])==2
                        for label,k in ((a,'A'),(b,'B')):
                            t=f'{lead}{count} {label} {item}'
                            assert resolve(t,menu)==(k,count),t
                            assert resolve(t,{**menu,'D':menu[k]}) is None
                            for veto in ('maybe ','cancel ','not ','if ','-','no '):
                                if veto=='-' and lead:continue
                                assert resolve(veto+t,menu) is None
    for t in ['two coffee and tea','coffee and tea','2.5 coffee','2-3 coffee','-2 coffee','0 coffee','coffee for 3 people','tea or coffee','coffee instead','a coffee without milk','never coffee','give me coffee and a tea','one tea; two coffee','one coffee\n','coffee? maybe','two coffee aka tea']:
        assert resolve(t,dict(A='coffee',B='tea',C='coffee and tea')) is None,t
    assert resolve('4 piece chicken',dict(A='4 piece chicken',B='piece chicken')) is None
    assert resolve('2 sandwiches',dict(A='Sandwich',B='Sub')) is None
    assert resolve('salad',dict(A='Salad',B='Fresh Salad')) is None
    assert resolve('jalapeno burger',dict(A='Jalapeño Burger',B='Jalapeno Burger')) is None
    assert receipt('3 Lime-Tea',dict(A='Lime-Tea',B='Lime Tea'))==('A',3)
    assert receipt('3 Lime-Tea',dict(A='Lime-Tea',B='Lime-Tea')) is None
    assert 'size' in separate(['small hot tea','large hot tea','small hot coffee','large iced tea'])
    print('Verified menu order, variant swaps, collisions, blocked requests and literal POS mode.')
if __name__=='__main__':test()
