"""Anchor a request on each complete item span before parsing its context."""
import re
from portions import COUNT,NUMBER,LEAD,VERB,aliases,norm,number,SIDE_PORTIONS,pizza
from replay import replay

# Treat conjunctions as item content only when they are inside an exact name.
START=rf"(?:hey[,!.]? |yes,? i do\. |and |hi there[,!.]? |and then,? )?{LEAD}"
ACTION=rf"(?:{VERB}|i'm looking to (?:order|get|have)|i (?:like|wish) to (?:order|have|get)|i would like to have)"
BEFORE=re.compile(START+rf"(?:(?P<verb>{ACTION}) )?(?P<for>for )?(?P<n>{COUNT})(?: (?P<last>last))?(?: (?P<unit>orders?|sides?|dishes|dish) of)?")
AFTER=re.compile(rf"(?:for (?P<who>me|myself|us|one|{COUNT} (?:people|guests?|persons?)|(?:two|2) (?:different )?people, (?:myself|me) and (?:a|my) (?:friend|colleague|partner|guest)))?(?:,? ?please)?[.!]?")
def align(text,labels,side_portions=SIDE_PORTIONS):
    if (not isinstance(text,str) or len(text)>300 or any(c in text for c in '\n\r;?')
        or not isinstance(labels,dict) or set(labels)!=set('ABC')
        or any(not isinstance(v,str) or not 1<=len(v)<=80 for v in labels.values())):return []
    s=norm(text).replace('’',"'")
    if re.search(r'\b(?:unless|cancel|if|not|never|without|instead|maybe|each|per|tomorrow|or|except)\b',s):return []
    found=[]
    for k,v in labels.items():
        label=norm(v)
        if not re.fullmatch(r"[a-z0-9][a-z0-9' -]*",label):continue
        for name in aliases(label):
            for hit in re.finditer(r'(?<= )'+re.escape(name)+r'(?= |[.!,]|$)',s):
                left=s[:hit.start()].rstrip()
                right=s[hit.end():].lstrip()
                a,b=BEFORE.fullmatch(left),AFTER.fullmatch(right)
                if not a or not b:continue
                if ' and ' in name and all(any(norm(x)==part for x in labels.values()) for part in name.split(' and ')):continue
                if not a['verb'] and (left!=a['n'] or b['who']):continue
                if a['for'] and (not a['verb'] or not a['verb'].endswith('order') or b['who']):continue
                qty=number(a['n'])
                if a['unit']:
                    if a['unit'].endswith('s')!=(qty!=1):continue
                    if a['unit'].startswith('side') and label not in side_portions:continue
                cmd=['add',k,qty]
                if replay(dict.fromkeys('ABC',0),[[cmd]])[0]=='ok':
                    found.append(dict(command=cmd,before=left,item=name,after=right,
                        quantity=a['n'],unit=a['unit'],party=b['who'],span=list(hit.span())))
    return found

def order(t,l):
    r=align(t,l)
    return r[0]['command'] if len(r)==1 else None

def sized(t):
    if not isinstance(t,str) or len(t)>300 or '\n' in t:return
    s=norm(t)
    s=re.sub(r'^(?:i (?:wish|like|want|need) to (?:have |get )?|have |i would like to have )','',s)
    s=re.sub(r'\b(small|medium|large) size (?=[a-z])',r'\1 ',s,count=1)
    s=re.sub(r'(?<=pizza) only$|(?<=pizzas) only$','',s)
    return pizza(s)
