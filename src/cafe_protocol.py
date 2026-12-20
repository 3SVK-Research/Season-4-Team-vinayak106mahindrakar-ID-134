"""Unmodified coffee inputs. Reject out-of-catalogue drinks and customizations."""
from pathlib import Path
import re,hashlib,json
from bridge import decision
from bridge_eval import generate,normalized,h
from permutation import variants,audit
from pack_policy import norm
MENU={'A':'coffee','B':'espresso','C':'cappuccino'}
def data(folder):
    buf=(folder/'amazon-coffee.json').read_bytes()
    assert hashlib.sha256(buf).hexdigest()=='e8272ec4f91aff632b3b31acbc5014e9c887541839d8bd5698eb1cd5237f7b66'
    return [x['SRC'] for x in map(json.loads,buf.splitlines())]
def blind(folder,model,tag):
    texts=data(folder)
    cache=generate(model,(q for t in texts for q,_ in variants(t,MENU)))
    with open('results/'+tag+'-cafe.jsonl','x') as out:
        for i,t in enumerate(texts):
            votes=audit(t,MENU,cache)
            args=t,MENU,dict.fromkeys(MENU,'?'),dict.fromkeys(MENU,0)
            cmd,why=decision(*args,order_mode=True,model=lambda t,l:votes)
            print(json.dumps(dict(i=i,sha=h(t),votes=votes,cmd=cmd,why=why)),file=out)
if __name__=='__main__':
    import sys
    blind(Path(sys.argv[1]),*sys.argv[2:])
