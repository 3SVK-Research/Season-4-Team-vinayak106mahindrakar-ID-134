"""Local-only new order preview with an optional diagnostic model."""
from roles import explain
from collections import Counter
from functools import lru_cache

MENU={'A':'pizza','B':'french fries','C':'hot dogs'}
CAFE={'A':'brownie','B':'large pizza','C':'fettuccine alfredo'}

@lru_cache(maxsize=1)
def weights(folder):
    from mlx_lm import load
    return load(folder)

def diagnostic(t,l,folder):
    from mlx_lm import batch_generate
    from portion_models import queries,decode
    net,tok=weights(folder)
    batch=list(queries(t,l,'portions'))
    tokens=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=True,
            enable_thinking=False,add_generation_prompt=True) for p,_ in batch]
    result=batch_generate(net,tok,tokens,max_tokens=12,verbose=False)
    return [decode(s.strip(),mapping,'portions') for s,(_,mapping) in zip(result.texts,batch,strict=True)]

def request(d,folder=None):
    t=d['text']
    if not isinstance(t,str) or not 0<len(t)<=300:raise ValueError('invalid length')
    menu=CAFE if d.get('cafe') is True else MENU
    result=explain(t,menu)
    if not result['command']:
        from ask_menu import question
        result['choices']=question(t,menu)['choices']
    result['available']=bool(folder)
    if d.get('diagnose') is True and folder:
        votes=diagnostic(t,menu,folder)
        cmd=result['command']
        target='ADD '+cmd[1]+' '+str(cmd[2]) if cmd else 'ASK'
        result.update(agreement=votes.count(target),all_same=len(set(votes))==1)
    return result
