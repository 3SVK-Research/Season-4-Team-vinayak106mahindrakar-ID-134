"""Final source check, with untouched counts kept separate from replay."""
from service_probe import *
from alignment_score import read,joined,count
import hashlib
from collections import defaultdict

def validate(folder):
    for tag,expected in zip(MENUS,['8939c6c9c68536a1efebfcbb4cf4b601da2e935052c287766a74351eabff94ec',
        '94a4f2d54b47e497f2676a6f9302b4def0d2f385cf4db659ca8c290bf33989db',
        '4b005be878befbcc01b33be8f525e1e714a509c9cd5683e1b198e7970f10f743'],strict=True):
        src=(folder/(tag+'.json')).read_bytes()
        assert hashlib.sha256(src).hexdigest()==expected
        for line in src.splitlines():
            exr=json.loads(line)['EXR']
            assert re.search(r'\((SIDE_ORDER|DRINK_ORDER|TOPPING|SIZE|MAIN_FILLING|BASE_SANDWICH|SALSA_TOPPING|RICE_FILLING|BEAN_FILLING|COMPLEX) ',exr) or 'double_cheese_burger' in exr,exr
    for lock,(tag,i,t,l) in zip(read('service'),final_inputs(folder),strict=True):
        assert lock==[tag,i,h(t),order(t,l),preview(t,l)]

def score():
    prior={(tag,i):(d,g,new) for tag,i,d,g,old,new in joined() if 'pizza' not in tag}
    gold=json.loads(Path('../assets/service-refs.json').read_text())
    parts=defaultdict(list)
    fresh=set()
    for tag,i,d,a,b in read('service'):
        if tag.startswith('prior-'):
            old,g,c=prior[tag[6:],i]
            assert old==d and a==c
            tag='replay'
        else:
            assert d not in fresh
            fresh.add(d)
            g=gold.get(str(i)) if tag=='last' else None
        parts[tag].append((g,a,b))
        if b!=g:print(tag,i,g,b)
    assert not fresh.intersection(x[0] for x in prior.values())
    assert len(parts['replay'])==641 and len(fresh)==619
    out={k:{name:count([(x[0],x[j]) for x in rows]) for j,name in [(1,'span'),(2,'final')]} for k,rows in parts.items()}
    print({k:v['final'] for k,v in out.items()})
    Path('../assets/service-summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:validate(Path(sys.argv[1]))
    score()
