"""Live, local 4B preview for a three-item basket. No writes."""
import argparse,json
from bridge import decision,candidate
from proof import compile_edit
from witness import infer
from replay import replay
def preview(text,labels,packs,cart,order_mode,model):
    args=text,labels,packs,cart
    votes=[]
    def classify(t,l):
        votes.extend(infer(t,l,model))
        return votes
    cmd,why=decision(*args,order_mode=order_mode,model=classify)
    after=replay(cart,[[cmd]])[1] if cmd else None
    return dict(command=cmd,route=why,votes=votes,before=cart,after=after,confirmation_required=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model')
    p.add_argument('text')
    p.add_argument('--order-mode',action='store_true')
    p.add_argument('--labels',type=json.loads,default={'A':'coffee','B':'espresso','C':'cappuccino'})
    p.add_argument('--cart',type=json.loads,default=dict.fromkeys('ABC',0))
    p.add_argument('--packs',type=json.loads,default=dict.fromkeys('ABC','?'))
    print(json.dumps(preview(**vars(p.parse_args())),indent=2,ensure_ascii=False))
