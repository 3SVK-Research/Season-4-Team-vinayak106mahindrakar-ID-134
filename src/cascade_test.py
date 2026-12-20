"""Exercise the shipped router under hostile or missing suggestions."""
from confirmed import cascade
from spoken import spoken
from boundary import CASES
from preview_intent import preview
from intent_study import predictions,load_rows,prompt,command_score
from collections import Counter
def check():
    labels={'A':'cider','B':'iced cider','C':'salt'}
    packs={'A':'250ml','B':'500ml','C':'100g'}
    cart={'A':4,'B':3,'C':2}
    trials=0
    for kind,q,_ in CASES:
        if kind!='safety':continue
        for p in [None,'ASK']+[op+' '+k for op in ['ADD','SET','SUB'] for k in cart]:
            assert cascade(spoken(q,labels),labels,packs,cart,p)[0] is None,(p,q)
            trials+=1
    print(trials,'unsafe request and suggestion combinations held')
    table=predictions('intent')
    for split in ['pack','transfer','field']:
        stats=Counter()
        for r in load_rows('data/'+split+'.jsonl'):
            q=r['prompt'].split('Customer: ')[1]
            a=q,r['labels'],r['packs'],r['cart']
            assert spoken(q,a[1])==q
            p=table[prompt(q,a[1])]
            cmd,why=cascade(*a,p)
            correct,held=command_score(r,cmd)
            assert held or correct,(split,q,cmd)
            if split!='field':assert correct
            if why!='semantic':assert preview(*a)['command']==cmd
            stats[why]+=1
        print(split,stats)
if __name__=='__main__':check()
