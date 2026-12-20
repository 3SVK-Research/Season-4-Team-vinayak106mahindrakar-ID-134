"""Single-request inference, no side effects. Run from src."""
import argparse,json
from confirmed import cascade
from spoken import spoken
from intent_data import prompt
from replay import replay

def preview(text,labels,packs,cart,model=None):
    text=spoken(text,labels)
    args=text,labels,packs,cart
    cmd,reason=cascade(*args)
    program=None
    if model and cmd is None and reason=='confirm direction':
        from mlx_lm import load,generate
        lm,tok=load(model)
        tokens=tok.apply_chat_template([dict(role='user',content=prompt(text,labels))],
            tokenize=True,enable_thinking=False,add_generation_prompt=True)
        program=generate(lm,tok,prompt=tokens,max_tokens=12,verbose=False)
        cmd,reason=cascade(*args,program)
    return dict(before=cart,proposed=replay(cart,[[cmd]])[1] if cmd else None,
                command=cmd,program=program,reason=reason,
                method='intent' if program is not None else reason if cmd else 'hold',
                confirmation_required=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('text')
    p.add_argument('--labels',type=json.loads,default={'A':'tea','B':'iced tea','C':'sugar'})
    p.add_argument('--packs',type=json.loads,default={'A':'250ml','B':'125ml','C':'500g'})
    p.add_argument('--cart',type=json.loads,default={'A':2,'B':4,'C':3})
    p.add_argument('--model',help='Local merged Intent 2B directory. Omit for the lexical fallback.')
    print(json.dumps(preview(**vars(p.parse_args())),ensure_ascii=False,indent=2))
