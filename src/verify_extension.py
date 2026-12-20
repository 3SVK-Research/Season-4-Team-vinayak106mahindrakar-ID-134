"""Recompute summary claims independently of report prose."""
import csv
from pathlib import Path
def rows(name):
    with Path('../assets',name+'.csv').open(newline='') as f:return list(csv.DictReader(f))
d=rows('dialogue')
assert len(d)==1035
for name,n in [('woz',18),('self',5)]:
    selected=[r for r in d if r['source']==name and r['reference']!='unscored']
    assert len(selected)==100
    assert sum(r['preview']!='None' for r in selected)==n
    assert all(r['preview']=='None' or r['preview']==r['reference'] for r in selected)
assert sum(r['reference'] not in ('None','unscored') for r in d)==27
s=rows('proof')
assert len(s)==2080 and sum(not r['old'] and bool(r['new']) for r in s)==169
assert all(r['correct']=='True' for r in s)
h=rows('hard')
assert len(h)==1344 and sum(bool(r['expected']) for r in h)==144
for k,n in [('new',140),('old',92)]:
    assert sum(bool(r[k]) for r in h)==n
    assert all(not r[k] or r[k]==r['expected'] for r in h)
f=rows('freeform')
assert len(f)==60 and sum(bool(r['current']) for r in f)==18
assert all(not r['current'] or r['current']==r['reference'] for r in f)
p=rows('planner')
assert len(p)==828
assert [sum(int(r[k]) for r in p) for k in ['worlds','all','fixed','greedy','planned']]==[16704,66240,30888,23708,23628]
v=rows('votes')
assert len(v)==912 and sum(r['unanimous']=='False' for r in v)==144
print('All extension totals and decision checks passed')
