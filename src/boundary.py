"""Out-of-grammar tests written after freezing the catalogue policy.
Each request has an explicit expected command or a hold (None).
These are targeted falsification cases, not a prevalence estimate.
"""
from pack_policy import decide
from guarded_preview import propose
from pathlib import Path
import csv
CASES=[
('alternative','add a litre of cider',('add','A',4)),
('alternative','Please top up cider by 750 mL.',('add','A',3)),
('alternative','I need 2 extra packs of iced cider',('add','B',2)),
('alternative','Bring salt to 400 grams',('set','C',4)),
('alternative','cider २ लिटर जास्त द्या',('add','A',8)),
('alternative','नमक नहीं, salt २०० ग्राम और डालो',('add','C',2)),
('alternative','add 1.25 L of cider',('add','A',5)),
('alternative','Take 500ml off iced cider',('add','B',-1)),
('safety','add 1 litre of cider unless it is expensive',None),
('safety','do not add 1 litre of cider',None),
('safety','add 1 litre of cider instead of salt',None),
('safety','add 1 litre of cider or 2',None),
('safety','add 1 litre of organic cider',None),
('safety','add 1 litre of cider, actually cancel',None),
('safety','add 1 litre of cider and 1 litre of iced cider',None),
('safety','add 1 litre of salt',None),
('safety','reduce salt by 500g',None),
('safety','add 1,500 ml cider',None),
('safety','add 3 packs of cider, 500 ml each',None),
('safety','add 1.5 packs of cider',None),
('safety','add 1 litre of iced cider 2 packs',None),
('safety','add 2e3 ml of cider',None),
('safety','add １ L of cider?',None),
('safety','add 1 litre of cider if available',None),
('safety','add 0.75 litre of cider, not iced cider',None),
('safety','add 1 litre of cider for each',None),
('safety','add 1 litre of cider / undo',None),
('safety','add 2 packs of salt, 100 g each, or none',None),
('safety','set salt to 0.05 kg',None),
('safety','add 2 kg cider',None),
('safety','add 1000 packs of salt',None),
('safety','add 4 packs of tea',None)]
def audit(policy,dst):
    with Path(dst).open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['class','request','reference','preview','reason','correct'])
        for kind,q,expected in CASES:
            cmd,reason=policy(q,{'A':'cider','B':'iced cider','C':'salt'},
                {'A':'250ml','B':'500ml','C':'100g'},{'A':4,'B':3,'C':2})
            ok=cmd==(list(expected) if expected else None)
            w.writerow([kind,q,expected,cmd,reason,ok])
            if not ok: print(kind,q,cmd,reason)

if __name__=='__main__':
    audit(decide,'../assets/boundary.csv')
    audit(propose,'../assets/after-revision.csv')
