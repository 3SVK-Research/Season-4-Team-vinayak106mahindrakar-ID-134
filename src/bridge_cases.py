"""Local-only scorer. Keep public transcript text out of the repository."""
import csv,json,hashlib
from pathlib import Path
from external import FILES,GOLD
from unseen import TRIALS,HOLDS
def cases(folder):
    for t,n in TRIALS+[(t,None) for t in HOLDS]:
        labels={'A':'water','B':'lime water','C':'cola'}
        key='B' if 'lime water' in t.casefold() else 'A'
        gold=None if n is None else ['set' if isinstance(n,str) else 'add',key,int(n)]
        yield 'freeform',(t,labels,dict.fromkeys(labels,'250ml'),dict.fromkeys(labels,8)),gold
    for name,digest in FILES.items():
        buf=(folder/(name+'.json')).read_bytes()
        assert hashlib.sha256(buf).hexdigest()==digest
        data={x['conversation_id']:x for x in json.loads(buf)}
        labels={'A':'coffee','B':'espresso','C':'cappuccino'}
        with open('../assets/dialogue.csv',newline='') as f:
            for row in csv.DictReader(f):
                if row['source']!=name or row['reference']=='unscored':continue
                t=next(x['text'] for x in data[row['conversation']]['utterances'] if x['index']==int(row['turn']))
                assert hashlib.sha256(t.encode()).hexdigest()==row['text_sha256']
                i=int(row['index'])
                gold=next((['add',k,1] for k,indices in GOLD[name].items() if i in indices),None)
                if name=='woz' and i==32:gold=['add','C',2]
                yield name,(t,labels,dict.fromkeys(labels,'?'),dict.fromkeys(labels,0)),gold
