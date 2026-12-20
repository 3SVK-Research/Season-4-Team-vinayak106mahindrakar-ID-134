"""Serve exact-input cached predictions or optional live inference."""
from functools import lru_cache
from bridge_eval import h,load_rows
from bridge import decision
from permutation import variants,audit
from witness import infer
from replay import replay

@lru_cache(maxsize=1)
def archive():
    return dict(load_rows('results/bridge4-audit.jsonl'))
def request(d,folder=None):
    t,l,p,c=(d[k] for k in ('text','labels','packs','cart'))
    mode=d.get('intake',False)
    if not isinstance(t,str) or len(t)>300 or type(mode)!=bool:raise ValueError('invalid input')
    if not isinstance(l,dict) or set(l)!=set('ABC') or any(not isinstance(v,str) or len(v)>100 for v in l.values()):raise ValueError('invalid slot')
    if mode and (not isinstance(c,dict) or any(c.values())):raise ValueError('expected empty cart')
    source='existing interpreter'
    votes=[]
    def support(t,l):
        nonlocal source,votes
        try:
            table={q:archive()[h(q)] for q,_ in variants(t,l)}
            votes=audit(t,l,table)
            source='archived 4B'
        except KeyError:
            if folder:
                votes=infer(t,l,folder)
                source='live local 4B'
            else:source='no matching model record'
        return votes
    cmd,reason=decision(t,l,p,c,mode,support)
    return dict(command=cmd,route=reason,votes=votes,source=source,
        after=replay(c,[[cmd]])[1] if cmd else None)
