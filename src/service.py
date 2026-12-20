"""Empty-order intake. Keep a trace of every accepted interpretation."""
import re
from align import align
from portions import norm,number,COUNT,SIDE_PORTIONS

CONTEXT=re.compile(r"(?:(?:assistant|hello|hi|hey)[,!.\s]+)?(?:i|we) (?:would like|want) to (?:have|get|order) (?P<category>[a-z]+) food\. (?:i'm|we're) looking (?:for|to get) ")
REQUEST=re.compile(r"(?:(?:assistant|hello|hi|hey)[,!.\s]+)?(?:(?:i|we) (?:need|want|would like) (?:help (?:in )?(?:ordering|getting)|to (?:place|make|put in) an order for)|(?:i|we) wanted to (?:order|get)|(?:i'm|we're) looking (?:for|to order)) ")
CUISINE={'chinese','mexican','indian','thai','italian','greek','korean','japanese','american'}
def interpretations(t,l,side_portions=SIDE_PORTIONS):
    if not isinstance(t,str) or len(t)>300 or any(x in t for x in '\r\n;?'):return []
    s=norm(t).replace('’',"'")
    forms=[(s,'direct')]
    for pattern,mode in [(CONTEXT,'cuisine preference'),(REQUEST,'request')]:
        m=pattern.match(s)
        if m and (pattern!=CONTEXT or m['category'] in CUISINE):
            remainder=s[m.end():]
            if re.match(COUNT+r' ',remainder):
                forms.append(('order '+remainder,mode))
    if re.search(r', (?:yes|please|thanks|thank you)[.!]?$',s):
        forms.append((re.sub(r', (?:yes|please|thanks|thank you)[.!]?$','',s),'closing'))
    paths={}
    for form,mode in forms:
        for evidence in align(form,l,side_portions):
            cmd=tuple(evidence['command'])
            # A short form for a recipient must not hide another requested item.
            if evidence['party'] and any(norm(x)==evidence['party'] for x in l.values()):continue
            paths.setdefault(cmd,dict(evidence,mode=mode,normalized=form))
    return list(paths.values())

def preview(t,l,side_portions=SIDE_PORTIONS):
    choices=interpretations(t,l,side_portions)
    if len(choices)!=1:return None
    return choices[0]['command']

def explain(t,l):
    readings=interpretations(t,l)
    if len(readings)!=1:
        return dict(command=None,reason='More than one menu match' if readings else 'Need one complete item and quantity without unresolved details',readings=readings)
    r=readings[0]
    return dict(command=r['command'],readings=readings,reason='One grounded preview',item=l[r['command'][1]])
