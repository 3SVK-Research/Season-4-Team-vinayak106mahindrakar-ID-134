"""Last block of spoken turns plus independently sourced menu stress tests."""
from alignment_probe import *
from service import preview
MENUS={'burger':['burger','cheeseburger','hamburger'],'sub':['sub','sandwich','hoagie'],
    'burrito':['burrito','taco','bowl']}

def final_inputs(folder):
    seen=excluded(folder)
    for tag,i,t,l in inputs2(folder):
        seen.add(key(t))
        if l:yield 'prior-'+tag,i,t,l
    for tag,source in [('last',list(inputs(folder))[100:])]+[(k,None) for k in MENUS]:
        if tag!='last':
            l=dict(zip('ABC',MENUS[tag]))
            source=((json.loads(line)['SRC'],l) for line in (folder/(tag+'.json')).read_bytes().splitlines())
        n=0
        for t,l in source:
            if key(t) in seen:continue
            seen.add(key(t))
            yield tag,n,t,l
            n+=1

def freeze(folder):
    with open('results/service.jsonl','x') as f:
        for tag,i,t,l in final_inputs(folder):
            print(json.dumps([tag,i,h(t),order(t,l),preview(t,l)]),file=f)
if __name__=='__main__':freeze(Path(sys.argv[1]))
