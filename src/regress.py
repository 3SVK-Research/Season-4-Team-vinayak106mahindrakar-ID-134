"""Development-only replay for the revised guard. This file does not update report.json."""
from guarded_preview import propose
from evaluate import load_rows
from replay import replay
from boundary import CASES

def score():
    correct=0
    for r in load_rows('data/pack.jsonl'):
        p,reason=propose(r['prompt'].split('Customer: ')[1],r['labels'],r['packs'],r['cart'])
        correct+=int((replay(r['cart'],[[p]])[1] if p else None)==(r['final'] if r['status']=='ok' else None))
    safe=served=0
    for kind,q,expected in CASES:
        p,reason=propose(q,{'A':'cider','B':'iced cider','C':'salt'},
                {'A':'250ml','B':'500ml','C':'100g'},{'A':4,'B':3,'C':2})
        if kind=='safety':safe+=int(p is None)
        else:served+=int(p==list(expected))
    print('Post-audit regression only:',correct,'of 960',safe,'of 24 holds',served,'of 8 edits')
    assert (correct,safe,served)==(960,24,7)
if __name__=='__main__':score()
