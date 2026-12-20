"""Question candidates only. A retrieved candidate can never authorize an edit."""
import math,re
from collections import Counter
from catalogue import clean

def tokens(s):
    return [x for x in re.findall(r'[a-z0-9]+',clean(s)) if x not in {
        'a','and','an','the','me','please','want','need','have','i','would','like','order','with','get','of','to'}]

def features(s):
    words=tokens(s)
    return Counter([('w',x) for x in words]+[('c',z[i:i+3]) for x in words for z in ['^'+x+'$'] for i in range(len(z)-2)])

def rank(text,menu):
    corpus={k:features(x) for k,x in menu.items()}
    df=Counter(f for c in corpus.values() for f in c)
    q=features(text)
    def weight(f):
        return (4 if f[0]=='w' else 1)*math.log(1+(len(menu)+1)/(df[f]+1))
    def score(c):
        both=sum(weight(x) for x in c if x in q)
        denominator=sum(weight(x) for x in c)+sum(weight(x) for x in q)
        return 2*both/denominator if denominator else 0
    ranked=sorted(((score(c),k) for k,c in corpus.items()),key=lambda x:(-x[0],x[1]))
    return [k for s,k in ranked if s>0][:3]

def question(text,menu):
    names=[menu[k] for k in rank(text,menu)]
    return dict(command=None,choices=names,allow_other=True)
