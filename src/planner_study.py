"""Compare exact planning against fixed-order and one-step decision entropy."""
import csv,itertools,math
from collections import Counter
from worlds import plan
def costs(rows,axes,greedy):
    def decisions(sub):
        return Counter(tuple(x['command'] or []) for x in sub)
    if len(decisions(rows))==1:return 0,0
    options=[]
    for k in axes:
        groups={}
        for r in rows:groups.setdefault(r['inputs'][k],[]).append(r)
        if len(groups)==1:continue
        entropy=sum(n*math.log2(len(g)/n) for g in groups.values() for n in decisions(g).values())
        options.append((round(entropy,10),k,groups))
    _,k,groups=min(options,key=lambda x:x[0]) if greedy else options[0]
    cost=[costs(g,[a for a in axes if a!=k],greedy) for g in groups.values()]
    return 1+max(d for d,s in cost),len(rows)+sum(s for d,s in cost)
def study():
    labels=dict(zip('ABC',['tea','iced tea','sugar']))
    cart=dict(zip('ABC',[2,4,5]))
    phrases=['add 1 L of tea','add 2 packs of tea','add 500ml of tea','add 1 L of iced tea',
             'remove 1 L of iced tea','set sugar to 1 kg','add 1 kg of tea','add 1000ml of tea']
    total=Counter()
    with open('../assets/planner.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['requests','packs','worlds','all','fixed','greedy','planned','depth','question'])
        for n in [1,2,3]:
            for group in itertools.combinations(phrases,n):
                for a,b in itertools.product([['250ml','500ml'],['250ml','?'],['300ml','400ml']],repeat=2):
                    sizes={'A':a,'B':b,'C':['200g','250g']}
                    r=plan(list(group),labels,sizes,cart)
                    axes=['request','A','B','C']
                    fixed=costs(r['worlds'],axes,False)
                    greedy=costs(r['worlds'],axes,True)
                    count=r['count']
                    full=(3+int(n>1))*count
                    planned=round(r['mean']*count)
                    assert (r['depth'],planned)<=fixed and (r['depth'],planned)<=greedy
                    total.update(dict(cases=1,worlds=count,full=full,fixed=fixed[1],greedy=greedy[1],planned=planned,skip=int(r['depth']==0)))
                    w.writerow([group,sizes,count,full,fixed[1],greedy[1],planned,r['depth'],(r['question'] or {}).get('key')])
    print(total)
if __name__=='__main__':study()
