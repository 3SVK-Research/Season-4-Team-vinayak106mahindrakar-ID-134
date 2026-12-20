"""Recover only fully consumed count-bearing requests. Existing holds are preserved on ambiguity."""
import re
from service import interpretations
from portions import norm,COUNT,number,aliases,SIDE_PORTIONS
from replay import replay

INTRO=r'(?:(?:well|sure|okay|ok|great|hi|hello|yes|thanks)[,.!]? ){0,2}'
VERB=r"(?:(?:i|we)(?:'d like| would like| want| wanted| need) to (?:add|get|order|buy)|(?:please )?(?:add|get me|give me|order|bring me)|let me get)"
START=re.compile(INTRO+rf"(?:(?P<verb>{VERB}) )?(?P<n>{COUNT}) (?:(?P<unit>orders?|servings?|portions?) of (?:the )?)?")
END=re.compile(r"(?:,? please)?[.!]?")

def resolve(t,l,side_portions=SIDE_PORTIONS):
    if not isinstance(t,str) or len(t)>300 or any(x in t for x in '\r\n;?'):return []
    if not isinstance(l,dict) or set(l)!=set('ABC') or any(not isinstance(v,str) or not 1<=len(v)<=80 for v in l.values()):return []
    prior=interpretations(t,l,side_portions)
    if prior:return prior
    s=norm(t).replace('’',"'")
    if re.search(r'\b(if|never|not|maybe|instead|each|per|without|cancel|or|except|unless|tomorrow|thinking)\b',s):return []
    candidates={}
    for k,v in l.items():
        name=norm(v)
        if not re.fullmatch(r"[a-z0-9][a-z0-9' -]*",name):continue
        if ' and ' in name and all(any(norm(x)==p for x in l.values()) for p in name.split(' and ')):continue
        for item in aliases(name):
            for m in re.finditer('(?<= )'+re.escape(item)+r'(?= |[.,!]|$)',s):
                left,right=s[:m.start()],s[m.end():]
                a=START.fullmatch(left)
                if not a or not END.fullmatch(right):continue
                if not a['unit'] and not a['verb']:continue
                n=number(a['n'])
                if a['unit'] and a['unit'].endswith('s')!=(n!=1):continue
                if not a['verb'] and not left.startswith(a['n']+' '):continue
                cmd=['add',k,n]
                if replay(dict.fromkeys('ABC',0),[[cmd]])[0]=='ok':
                    candidates[k]=dict(command=cmd,mode='bounded request',quantity=a['n'],unit=a['unit'],party=None,
                        item=item,before=left.strip(),after=right.strip(),span=list(m.span()),normalized=s)
    return list(candidates.values())
def preview(t,l,side_portions=SIDE_PORTIONS):
    a=resolve(t,l,side_portions)
    return a[0]['command'] if len(a)==1 else None
def explain(t,l,side_portions=SIDE_PORTIONS):
    a=resolve(t,l,side_portions)
    if len(a)!=1:
        reason='More than one menu match' if a else 'Specify a single item and count, without unresolved details'
        if not a and re.search(r'\bfor \w+ (?:people|persons?|guests?)\b',norm(t)):reason='How many items in total? Party size alone cannot determine quantity.'
        return dict(command=None,reason=reason,readings=a)
    cmd=a[0]['command']
    return dict(command=cmd,readings=a,reason='One verified count',item=l[cmd[1]])
