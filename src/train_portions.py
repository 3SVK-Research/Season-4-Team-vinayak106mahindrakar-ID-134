"""Joint item, quantity and abstention. No benchmark files are read."""
import csv,random
from pathlib import Path

def prompt(t,l):
    return ("Empty order. Return ADD itemID count for one exact menu item, or ASK if unclear, conditional, customized beyond the menu, or multiple. Party size is not count. "+
            ', '.join(k+'='+v for k,v in l.items())+' Customer: '+t)

def make():
    rng=random.Random(134138)
    bank=['naan','bean wrap','chicken wrap','wrap','fruit cup','onion rings','ramen','dumplings','pita','chowder','spicy ramen','steak','club sandwich','lime soda','large lime soda','soup','brown rice','fried rice','toast','milk tea','tea','falafel','latte','apple pie']
    nums='zero one two three four five six seven eight nine'.split()
    rows={}
    while len(rows)<8000:
        l=dict(zip('ABC',rng.sample(bank,3)))
        k,j=rng.sample('ABC',2)
        x,y=l[k],l[j]
        n,p=rng.sample(range(1,10),2)
        q=rng.choice([str(n),nums[n]]+(['a'] if n==1 else []))
        lead=rng.choice(["I'd like to order","I need","I just want","Get me","I want to get","We would like","I'll take","Please order","I need to order","Let me get","I would like to order","Give me"])
        unit=rng.choice(['','',('order' if n==1 else 'orders')+' of ','last ' if n==1 else ''])
        tail=rng.choice(['','',' for me',' for myself',' for '+nums[p]+' people',' for '+str(p)+' people',' for one'])
        phrase=f'{q} {unit}{x}'
        t=lead+' '+phrase+tail
        if rng.random()<0.15 and x in {'onion rings','brown rice','fried rice','toast'}:
            t=lead+' '+q+(' side of ' if n==1 else ' sides of ')+x+tail
        if rng.random()<0.45:
            t=rng.choice(['Maybe '+t,'If available '+t,t+' and '+y,t+' or '+y,t+' without salt',t+' each',t+' per person',t+' tomorrow',t+' instead of '+y,t+' with ketchup',t+'?',lead+' '+x,'Do not order '+phrase,lead+' '+q+' deluxe '+x,'How much is '+phrase,'Order for '+nums[p]+' people',t+' actually cancel that'])
            out='ASK'
        else:out=f'ADD {k} {n}'
        t=rng.choice(['','Hello, ','Okay, ','Hi, ','Yeah, then ','No, that is it. '])+t+rng.choice(['','.',', please.'])
        rows[prompt(t,l)]=out
    return rows

if __name__=='__main__':
    with Path('data/portions.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['prompt','completion'])
        w.writerows(make().items())
