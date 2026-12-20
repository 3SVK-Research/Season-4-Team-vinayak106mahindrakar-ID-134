"""Metamorphic tests of recipient invariance and qualifier sensitivity."""
from itertools import permutations
from service import preview,explain
from align import sized
from replay import replay
from collections import Counter

def test():
    total=Counter()
    for group in [('pizza','large pizza','cheese pizza'),('fries','french fries','hot dogs'),
                  ('beef and broccoli','chicken','soup'),('gyros','chicken gyros','gyro bowl')]:
        for layout in permutations(group):
            l=dict(zip('ABC',layout))
            for k,x in l.items():
                for n in [1,2,3,7,11,99,999]:
                    base=f"I'd like to order {n} {x}"
                    for party in ['myself','one','two people','3 guests','11 people','999 people']:
                        t=f'{base} for {party}, please.'
                        cmd=preview(t,l)
                        assert cmd==['add',k,n],(t,l,cmd)
                        assert replay(dict.fromkeys('ABC',0),[[cmd]])[1][k]==n
                        total['positive']+=1
                    for bad in [' if available',' or coffee',' or tea',' with no onions',' without nuts',' for 2 per person',' each',' instead','?',' and one more',' tomorrow',' except one',' for 3 people each',' unless closed',' but cancel it',' and add one']:
                        assert preview(base+bad,l) is None,(base,bad)
                        total['negative']+=1
                    for bad in ['Do not ','Never ','Maybe ','Can you check ','If possible ']:
                        assert preview(bad+base,l) is None
                        total['negative']+=1
    l=dict(zip('ABC',['pizza','pizzas','burger']))
    assert not preview('order two pizzas',l)
    assert not preview('order two pizzas',dict.fromkeys('ABC','pizza'))
    assert not preview('order a side of hot dogs',dict(zip('ABC',['fries','hot dogs','rice'])))
    assert not preview('order a side of fries',dict(zip('ABC',['fries','hot dogs','rice'])),set())
    assert not preview('order one fish and chips',dict(zip('ABC',['fish','chips','fish and chips'])))
    for n in ['-1','0','1000','01','1.5','1/2','a few','couple']:
        assert not preview('order '+n+' pizza',l)
    for t in ['two large pizzas with ham and bacon','two small pizzas, no cheese','two pizzas','two large pizzas?','two large pizzas with light ham']:
        assert not sized(t)
    assert sized('I would like two medium pizzas with ham')==['medium','ham',2]
    print(dict(total))
if __name__=='__main__':test()
