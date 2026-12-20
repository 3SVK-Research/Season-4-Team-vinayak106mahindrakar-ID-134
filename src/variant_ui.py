"""Optional three-rotation audit. This function cannot alter a preview."""
from functools import lru_cache
from variant_eval import questions,decode
from turn_guard import variants,rank,resolve
from anchored import anchor

@lru_cache(maxsize=1)
def load_model(folder):
    from mlx_lm import load
    return load(folder)

def audit(text,menu,folder):
    if not folder:return 'Start with --variants and a merged checkpoint to compare model readings.'
    if len(menu)<3:return 'Use at least three products for the rotation test.'
    from mlx_lm import batch_generate
    keys=list(dict.fromkeys(variants(text,menu)+rank(text,menu)+sorted(menu)))[:3]
    names=[menu[k] for k in keys]
    trials=list(questions(text,names))
    net,tok=load_model(folder)
    ids=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,
                     enable_thinking=False,add_generation_prompt=True) for q,order in trials]
    if any(len(tokens)>512 for tokens in ids):return 'Input too long for this audit.'
    results=batch_generate(net,tok,ids,max_tokens=12,verbose=False)
    decoded=[decode(s.strip(),order) for s,(_,order) in zip(results.texts,trials,strict=True)]
    if len(set(decoded))!=1:return 'Menu order changed the model answer. Treat it as unreliable.'
    if decoded[0] is None:return 'All three readings ask for clarification.'
    if decoded[0]=='invalid':return 'All three readings returned an invalid command.'
    i,count=decoded[0]
    proposed=(keys[i],count)
    decision=resolve(text,menu)
    if decision==proposed:return 'All three readings agree with the full-menu result.'
    if decision:return 'All three readings conflict with the full-menu result. Model suggestion suppressed.'
    if anchor(text,menu)==proposed:return 'Three readings and the full label agree. Confirm the intended product and quantity.'
    return 'Three readings agree with each other, but independent evidence is missing. Model suggestion suppressed.'
