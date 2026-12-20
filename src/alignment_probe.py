"""Replicate on a second disjoint wave. Never load references during prediction."""
from portions_probe import *
from align import order,sized

def inputs2(folder):
    seen=excluded(folder)
    for tag,i,t,l in further(folder):
        seen.add(key(t))
        yield 'replay-'+tag,i,t,l
    for tag,i,t,l,g,c in development(folder):yield 'dev-'+tag,i,t,l
    n=0
    for t,l in list(inputs(folder))[100:]:
        if key(t) in seen:continue
        seen.add(key(t))
        yield 'speech',n,t,l
        n+=1
        if n==160:break
    n=0
    for line in (folder/'PIZZA_dev.json').read_bytes().splitlines():
        t=json.loads(line)['dev.SRC']
        if key(t) in seen:continue
        seen.add(key(t))
        yield 'pizza',n,t,None
        n+=1

def freeze2(folder):
    with open('results/alignment.jsonl','x') as f:
        for tag,i,t,l in inputs2(folder):
            current=order(t,l) if l else sized(t)
            baseline=intake(t,l) if l else pizza(t)
            print(json.dumps([tag,i,h(t),baseline,current]),file=f)
if __name__=='__main__':freeze2(Path(sys.argv[1]))
