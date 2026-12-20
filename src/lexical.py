"""Tiny reproducible control. Fit token log odds only on affirmative training examples."""
from collections import Counter
from functools import lru_cache
from math import log
import csv
from resolver import ground
from pack_policy import AMOUNT,norm

@lru_cache(maxsize=1)
def fit():
    counts={k:Counter() for k in ['ADD','SET','SUB']}
    with open('data/intent.csv',newline='') as f:
        for r in csv.DictReader(f):
            y=r['completion']
            if y=='ASK':continue
            op,k=y.split()
            prefix,t=r['prompt'].split(' Customer: ')
            labels=dict(item.split('=') for item in ('A='+prefix.split(' A=')[1]).split(', '))
            context=norm(t).replace(norm(labels[k]),' ')
            words=AMOUNT.sub(' ',context).replace(',',' ').split()
            counts[op].update(set(words))
    vocab=set().union(*counts.values())
    scores={op:{w:log((freq[w]+1)/(sum(freq.values())+len(vocab))) for w in vocab}
            for op,freq in counts.items()}
    return scores

def classify(text,labels,packs,cart):
    found,_=ground(text,labels,packs,cart)
    if not found:return 'ASK'
    k,_,words=found
    ranks=sorted((sum(table.get(w,0.) for w in sorted(set(words))),op) for op,table in fit().items())
    return ranks[-1][1]+' '+k if ranks[-1][0]-ranks[-2][0]>=log(3) else 'ASK'
