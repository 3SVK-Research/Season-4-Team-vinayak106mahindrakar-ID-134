"""Exact clarification planning over explicitly supplied readings and pack choices."""
from itertools import product
from functools import lru_cache
from proof import explain

def plan(readings,labels,sizes,cart,answers=None,model=None):
    if not isinstance(readings,list) or not 1<=len(readings)<=4 or any(not isinstance(t,str) or not 0<len(t)<=300 for t in readings):
        raise ValueError('Supply one to four complete readings')
    if not all(isinstance(d,dict) and set(d)==set('ABC') for d in (labels,sizes,cart)):
        raise ValueError('Supply three product slots')
    if not all(isinstance(v,str) and 0<len(v)<=64 for v in labels.values()):raise ValueError('Check names')
    if not all(isinstance(v,list) and 1<=len(v)<=4 and all(isinstance(s,str) and len(s)<=10 for s in v) for v in sizes.values()):
        raise ValueError('Supply one to four sizes per item')
    axes={'request':list(dict.fromkeys(readings))}
    axes.update({k:list(dict.fromkeys(sizes[k])) for k in 'ABC'})
    answers={} if answers is None else answers
    if not isinstance(answers,dict) or any(k not in axes or v not in axes[k] for k,v in answers.items()):
        raise ValueError('Unknown answer')
    axes={k:[answers[k]] if k in answers else v for k,v in axes.items()}
    worlds=[]
    hints={}
    for values in product(*axes.values()):
        t,*packs=values
        if model and t not in hints:hints[t]=model(t,labels)
        r=explain(t,labels,dict(zip('ABC',packs)),cart,hints.get(t))
        # Require the exact same operation as well as the resulting cart.
        key=tuple(r['command'] or ['HOLD'])
        worlds.append((values,key,r))
    @lru_cache(None)
    def solve(ids,budget):
        if len({worlds[i][1] for i in ids})==1:return 0,None
        if budget==0:return float('inf'),None
        choices=[]
        for axis in range(4):
            groups={}
            for i in ids:groups.setdefault(worlds[i][0][axis],[]).append(i)
            if len(groups)<2:continue
            cost=len(ids)+sum(solve(tuple(g),budget-1)[0] for g in groups.values())
            choices.append((cost,axis))
        return min(choices)
    for depth in range(5):
        total,j=solve(tuple(range(len(worlds))),depth)
        if total!=float('inf'):break
    question=None
    if j is not None:
        key=list(axes)[j]
        question=dict(key=key,title='Which request did you mean?' if key=='request' else 'Which pack size for '+labels[key]+'?',choices=axes[key])
    witness=next((i for i,w in enumerate(worlds) if w[1]!=worlds[0][1]),None)
    receipt=worlds[0][2] if j is None and worlds[0][2]['command'] else None
    return dict(count=len(worlds),depth=depth,mean=total/len(worlds),question=question,
        alternatives=len({w[1] for w in worlds}),receipt=receipt,
        witness=[0,witness] if witness is not None else [],
        worlds=[dict(inputs=dict(zip(axes,v)),command=r['command'],route=r['route'],after=r['after']) for v,k,r in worlds])
