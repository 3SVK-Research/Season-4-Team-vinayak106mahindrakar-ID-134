"""Paired wins and losses. No independent-sample assumption across utterances."""
from alignment_score import read,joined
from pathlib import Path
import json,csv

def compare():
    evidence=[]
    refs=json.loads(Path('../assets/service-refs.json').read_text())
    pairs=[r for r in joined() if 'pizza' not in r[0]]
    for (tag,i,d,g,_,cmd),a,b in zip(pairs,read('portions-paired'),read('portions2-paired'),strict=True):
        assert a[:3]==b[:3]==[tag,i,d]
        evidence.append((tag,i,d,g,cmd,a[3][0],b[3][0],len(set(a[3]))==1,len(set(b[3]))==1))
    for row,a,b in zip(read('service')[641:],read('portions-last'),read('portions2-last'),strict=True):
        tag,i,d,_,cmd=row
        assert a[:3]==b[:3]==row[:3]
        g=refs.get(str(i)) if tag=='last' else None
        evidence.append((tag,i,d,g,cmd,a[3],b[3],None,None))
    out={}
    with open('../assets/order-comparison.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['block','index','sha256','gold','parser_at_stage','portions4','portions2','stable4','stable2'])
        for tag,i,d,g,c,a,b,sa,sb in evidence:
            def code(x):return 'ASK' if not x else 'ADD '+x[1]+' '+str(x[2])
            w.writerow([tag,i,d,code(g),code(c),a,b,sa,sb])
            group='dev' if tag.startswith('dev-') else tag
            r=out.setdefault(group,dict(n=0,eligible=0,both_correct=0,only4=0,only2=0,neither=0,
                same_wrong_action=0,all_twelve_same_wrong_action=0,parser_wrong=0))
            r['n']+=1
            r['eligible']+=int(bool(g))
            if a==b==code(g):r['both_correct']+=1
            elif a==code(g):r['only4']+=1
            elif b==code(g):r['only2']+=1
            else:r['neither']+=1
            if a==b and a.startswith('ADD') and a!=code(g):
                r['same_wrong_action']+=1
                if sa and sb:r['all_twelve_same_wrong_action']+=1
            r['parser_wrong']+=int(bool(c) and c!=g)
            if sa is None:r['all_twelve_same_wrong_action']=None
    assert len(evidence)==1260
    Path('../assets/paired-counts.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':compare()
