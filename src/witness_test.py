from stress_proof import cases
from witness import recover,archived
from permutation import audit
from proof import compile_edit
from collections import Counter
from evaluate import load_rows
from intent_study import command_score
from worlds import plan
import csv
def check():
    table=archived()
    for split in ['pack','transfer','field']:
        for r in load_rows('data/'+split+'.jsonl'):
            args=(r['prompt'].split('Customer: ')[1],r['labels'],r['packs'],r['cart'])
            cmd,_=recover(args,audit(*args[:2],table))
            assert command_score(r,cmd)[0]
    counts=Counter()
    with open('../assets/recovery.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['line','language','before','after','route','correct'])
        for i,(args,ref,lang,k) in enumerate(cases(),1):
            votes=audit(*args[:2],table)
            before=compile_edit(*args)[0]
            after,why=recover(args,votes)
            w.writerow([i,lang,before,after,why,after==ref])
            assert after==ref,(args,ref,after)
            counts[why]+=1
    print(counts['six encodings + direction'],'additional supported actions')
if __name__=='__main__':check()
