"""Score Google Taskmaster-1 snapshots without distributing conversations."""
import sys,json,re,csv,hashlib
from collections import Counter
from pathlib import Path
from proof import compile_edit
from confirmed import cascade

FILES={'woz':'cd3bc4e968487315d412c044d30af2bf0a4b33c3ef8b74c589f1e1fa832bf72f',
       'self':'1e590ed0ccee279e40c2fb9e083d3b9417477c6bfe35ce5b2277167698dd858d'}
# Independent task-specific adjudication for the first 100 encounters each.
# One unqualified, explicit item in a standalone request. No channel, venue,
# prior context, fulfillment or customization assumptions. Questions withheld.
GOLD={'woz':{'A':[10,24,29,40,61,69,87],'B':[16,35,60,68],'C':[0,1,3,46,58,83,99]},
      'self':{'A':[0,19,47,60,69,99],'B':[],'C':[36,75]}}
def score(folder):
    labels={'A':'coffee','B':'espresso','C':'cappuccino'}
    sizes=dict.fromkeys(labels,'?')
    cart=dict.fromkeys(labels,0)
    with open('../assets/dialogue.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source','index','conversation','turn','text_sha256','reference','preview','old'])
        for name,digest in FILES.items():
            buf=(folder/(name+'.json')).read_bytes()
            assert hashlib.sha256(buf).hexdigest()==digest
            rows=[(x['conversation_id'],y['index'],y['text']) for x in json.loads(buf)
                  if x['instruction_id'].startswith('coffee') for y in x['utterances']
                  if y['speaker']=='USER' and len(y['text'])<=50 and
                  re.search(r'\b(coffees?|espressos?|cappuccinos?)\b',y['text'],re.I)]
            assert len(rows)=={'woz':325,'self':710}[name]
            ref={i:['add',k,1] for k,indices in GOLD[name].items() for i in indices}
            if name=='woz':ref[32]=['add','C',2]
            report=Counter()
            for i,(cid,index,t) in enumerate(rows):
                old=cascade(t,labels,sizes,cart)[0]
                cmd,_=compile_edit(t,labels,sizes,cart,order_mode=True)
                gold=ref.get(i)
                if i<100:
                    report['actionable']+=int(bool(gold))
                    report['correct']+=int(cmd==gold)
                    report['old_correct']+=int(old==gold)
                    report['wrong_preview']+=int(bool(cmd) and cmd!=gold)
                    if cmd and cmd!=gold:print('review',name,i,cmd)
                else:report['extra_previews']+=int(bool(cmd))
                w.writerow([name,i,cid,index,hashlib.sha256(t.encode()).hexdigest(),
                            str(gold) if i<100 else 'unscored',str(cmd),str(old)])
            print(name,report)
if __name__=='__main__':score(Path(sys.argv[1]))
