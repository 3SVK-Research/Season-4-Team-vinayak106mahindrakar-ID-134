"""Match a single complete order against a full menu without seeing the target cart."""
from collections import defaultdict
from portions import norm,COUNT,number,aliases
from roles import preview
import re

def clean(s):
    return norm(s).replace('’',"'").replace('&',' and ').replace('-',' ').replace('  ',' ').strip()

def shortlist(text,menu):
    s=' '+re.sub(r'[,.!?]',' ',clean(text))+' '
    ranked=[]
    for k,label in menu.items():
        name=clean(label)
        hit=max((len(a) for a in aliases(name) if ' '+a+' ' in s),default=0)
        shared=len(set(name.split())&set(s.split()))
        ranked.append((-hit,-shared,k))
    return [k for hit,shared,k in sorted(ranked)[:3]]

def bind(text,menu,spoken=False):
    if not isinstance(text,str) or not 0<len(text)<=300 or any(x in text for x in '?\n\r;'):return
    s=clean(text)
    if re.search(r'\b(not|never|if|cancel|without|instead|except|unless|maybe|thinking|each|per|or|later)\b',s):return
    # Unique complete menu resolution, including collisions outside a three-item shortlist.
    candidates=set()
    names=defaultdict(set)
    for k,v in menu.items():
        for a in aliases(clean(v)):names[a].add(k)
    for a,keys in names.items():
        if a not in s or len(a)<2:continue
        if ' and ' in a and all(x in names for x in a.split(' and ')):continue
        for k in keys:
            l={'A':clean(menu[k]),'B':'unavailable sentinel beta','C':'unavailable sentinel gamma'}
            cmd=preview(s,l)
            if cmd and cmd[1]=='A':candidates.add((k,cmd[2]))
        # In a dedicated order turn a bare singular menu name means one.
        # This convention is never used in the general cart editor.
        if spoken:
            m=re.fullmatch(r"(?:(?:okay|hi|yes|hello|sure|well)[,.]? )?(?:and )?(?:(?:i(?:'d like| want| need| would like)|let me get|give me|i'll (?:have|take)|can i get|i would like to order|i'd like to order|i'll just have|i'll get) )?(?:("+COUNT+r") )?"+re.escape(a)+r"(?:,? please)?[.,!]?",s)
            if m:
                for k in keys:candidates.add((k,number(m[1]) if m[1] else 1))
    if len(candidates)==1:return next(iter(candidates))
