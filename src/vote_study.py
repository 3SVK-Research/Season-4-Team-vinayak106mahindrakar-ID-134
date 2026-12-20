"""Count unique catalogue-language inputs and strict unanimous mistakes before arithmetic."""
from permutation import audit,new_inputs
from evaluate import load_rows
from intent_data import prompt
from stress_proof import cases
from collections import Counter
import csv

def score():
    table={r['prompt']:r['output'] for r in load_rows('results/intent-programs.jsonl')}
    extra=load_rows('results/permutations.jsonl')
    assert [r['prompt'] for r in extra]==new_inputs()
    table.update({r['prompt']:r['output'] for r in extra})
    with open('../assets/votes.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['split','text','labels','votes','gold_if_actionable','unanimous'])
        for split in ['pack','transfer','field','hard']:
            inputs={}
            if split=='hard':items=[(args[0],args[1],ref) for args,ref,*_ in cases()]
            else:
                import json
                items=[(r['prompt'].split('Customer: ')[1],r['labels'],json.loads(r['completion'])[0][0] if r['status']=='ok' else None) for r in load_rows('data/'+split+'.jsonl')]
            # Deduplicate catalogue permutations and pack worlds by sorting labels.
            for text,l,cmd in items:
                labels=sorted(l.values())
                key=text,tuple(labels)
                inputs.setdefault(key,None)
                if cmd:
                    ref=('SET' if cmd[0]=='set' else 'SUB' if cmd[2]<0 else 'ADD')+' '+'ABC'[labels.index(l[cmd[1]])]
                    assert inputs[key] in (None,ref)
                    inputs[key]=ref
            stats=Counter()
            for (text,names),gold in inputs.items():
                labels=dict(zip('ABC',names))
                votes=audit(text,labels,table)
                same=len(set(votes))==1
                stats.update(dict(n=1,unstable=int(not same)))
                if gold:
                    stats['actionable']+=1
                    if same:stats['correct' if votes[0]==gold else 'hold' if votes[0] in ('ASK','INVALID') else 'wrong']+=1
                w.writerow([split,text,labels,votes,gold,same])
            print(split,stats)
if __name__=='__main__':score()
