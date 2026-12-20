from natural_orders import design,Path,bind,shortlist,Counter,sys,json
from ask_menu import rank
def evaluate(folder):
    totals=Counter()
    for tag,t,m,g,options in design(folder):
        if tag!='dash' or bind(t,m,True):continue
        totals['held']+=1
        for name,f in [('lexical',shortlist),('weighted',rank)]:
            candidates=f(t,m)
            totals[name+'_top3']+=int(g[0] in candidates)
            totals[name+'_top1']+=int(g[0] in candidates[:1])
            totals[name+'_empty']+=int(not candidates)
    assert totals['held']==193
    print(totals)
    Path('../assets/ranking.json').write_text(json.dumps(totals,indent=2)+'\n')
if __name__=='__main__':evaluate(Path(sys.argv[1]))
