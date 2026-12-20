import json,sys
from pathlib import Path
import menu_probe,food2
from portions import intake
from bridge_eval import load_rows,h

def rows(folder):
    for tag,mod,n in [('food2',food2,120),('menu',menu_probe,100)]:
        refs=json.loads(Path('../assets/'+tag+'-references.json').read_text())
        old=load_rows('results/bridge4-'+tag+'.jsonl')
        for i,(t,l) in enumerate(list(mod.inputs(folder))[:n]):
            assert h(t)==old[i]['sha']
            yield tag,i,t,l,refs.get(str(i)),old[i]['cmd']
if __name__=='__main__':
    for tag,i,t,l,g,c in rows(Path(sys.argv[1])):
        p=intake(t,l)
        if p!=g:print(tag,i,t,l,g,p,c)
