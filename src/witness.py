"""Constrained recovery with an independent direction witness and six neural encodings."""
import re
from proof import compile_edit,slots,norm,spoken,ground,replay
from permutation import variants,audit
from functools import lru_cache
from evaluate import load_rows

# Deliberately bounded set of particles. Negation, timing, qualifiers, prices,
# second quantities and unknown words cannot be skipped.
PARTICLES=set(norm('please kindly the of from by to for me can you could would i my just in it amount quantity item product pack a an se ko mein me mujhe mera meri kar karo do dena de ji zara kr dijiye krdo का में से को मुझे कर दीजिए दें दो कृपया ने मधून मला करा द्या').split())-{'pack'}
SIGN={k:set(norm(s).split()) for k,s in {
 'ADD':'increase add extra more badha badhao jodo daal daalo बढ़ाओ जोड़ो वाढवा जोडा',
 'SUB':'subtract reduce remove deduct decrease ghata ghatao hata hatao nikaal nikalo निकालो घटाओ हटाओ काढा घटवा',
 'SET':'set total exactly rakho rakh कुल रखो एकूण ठेवा'}.items()}

def recover(args,votes):
    t,l,p,c=args
    # Preserve all structural, physical and bounds holds.
    base,why=compile_edit(*args)
    if base or why not in ('unsupported modifier','confirm direction','confirm operation or item'):return base,why
    if len(votes)!=6 or len(set(votes))!=1:return None,why
    s=slots(norm(spoken(t,l)).rstrip('.!।'),l)
    if not s:return None,why
    k,m,frame=s
    words=frame.split()
    if len(words)!=len(set(words)) or not {'q','x'}<=set(words):return None,why
    content=set(words)-PARTICLES-{'q','x'}
    if len(content)!=1:return None,why
    ops=[op for op,marks in SIGN.items() if content<=marks]
    if len(ops)!=1 or votes[0]!=ops[0]+' '+k:return None,why
    op=ops[0]
    grounded,_=ground('add '+m[0]+' of '+l[k],l,p,c)
    if not grounded or grounded[0]!=k:return None,why
    n=grounded[1]
    cmd=['set' if op=='SET' else 'add',k,-n if op=='SUB' else n]
    if replay(c,[[cmd]])[0]!='ok':return None,'outside basket limits'
    return cmd,'six encodings + direction'

@lru_cache(maxsize=1)
def archived():
    return {r['prompt']:r['output'] for name in ['intent-programs','permutations']
            for r in load_rows('results/'+name+'.jsonl')}

def infer(text,labels,folder):
    from mlx_lm import load,batch_generate
    model,tok=load(folder)
    queries=[p for p,_ in variants(text,labels)]
    tokens=[tok.apply_chat_template([dict(role='user',content=p)],tokenize=True,
        enable_thinking=False,add_generation_prompt=True) for p in queries]
    raw=batch_generate(model,tok,tokens,max_tokens=12,verbose=False)
    return audit(text,labels,dict(zip(queries,raw.texts,strict=True)))

if __name__=='__main__':
    import sys
    args=('pani se 0.875 litre hata do',{'A':'pani','B':'nariyal pani','C':'thanda pani'},
          dict.fromkeys('ABC','125ml'),{'A':15,'B':17,'C':21})
    votes=infer(*args[:2],sys.argv[1])
    print(votes,recover(args,votes))
