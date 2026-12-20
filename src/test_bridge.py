"""Check count extraction, model voting and vetoes independently of checkpoint output."""
from bridge import decision
from itertools import permutations
from replay import replay
def checks():
    n=0
    for items in permutations(['tea','white tea','coffee']):
        labels=dict(zip('ABC',items))
        packs=dict.fromkeys('ABC','?')
        for k in labels:
            for op,phrase in [('ADD','I need another'),('SET','leave just'),('SUB','take')]:
                for amount in (1,2,3,7,16,998,999):
                    for before in [0,1,8,999]:
                        cart=dict.fromkeys('ABC',before)
                        text=f'{phrase} {amount} bottles '+('off' if op=='SUB' else 'of')+' '+labels[k]
                        value={'ADD':before+amount,'SET':amount,'SUB':before-amount}[op]
                        expected=dict(cart,**{k:value}) if 0<=value<=999 else None
                        votes=[op+' '+k]*4+['ASK','INVALID']
                        cmd,why=decision(text,labels,packs,cart,model=lambda *_:votes)
                        observed=replay(cart,[[cmd]])[1] if cmd else None
                        assert observed==expected,(text,observed,expected)
                        n+=1
            for text in ['please get me one '+labels[k]+' tomorrow','if available order two '+labels[k],
                         'get me one '+labels[k]+' with cream','never order me a '+labels[k]+' please',
                         'order one '+labels[k]+'?','can you order me a '+labels[k]+' unless expensive']:
                assert not decision(text,labels,packs,dict.fromkeys('ABC',0),True,lambda *_:['ADD '+k]*6)[0]
    print(n,'count and bound checks plus order controls passed')
if __name__=='__main__':checks()
