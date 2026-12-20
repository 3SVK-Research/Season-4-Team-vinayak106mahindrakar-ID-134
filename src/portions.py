"""Strict order intake. Enumerate complete readings, then require one effect."""
import re
from bridge import COUNT, NUMBER, REQUEST, PREFIX
from pack_policy import norm
from replay import replay

def number(token):
    return int(token) if token.isdigit() else NUMBER[token]

LEAD=rf"(?:(?:hi|hello|okay|ok|yeah|yes|sure|alright|then)[,.]? |no,? that(?:'s| is) (?:it|all)\. ){{0,3}}(?:please )?"
VERB=rf"(?:{REQUEST}|{PREFIX}|(?:i|we) (?:just )?(?:want|need|would like) to (?:order|get)|i'd like to (?:order|get)|i(?:'ll| will) have|i(?:'ll| will) take|(?:can|could|may) i (?:get|have|order)|please give me|add)"
TAIL=rf"(?: for (?P<party>myself|me|us|one|{COUNT} (?:people|persons?|guests?)))?(?:,? please)?[.!]?"
FORM=re.compile(LEAD+rf"(?P<verb>{VERB}) (?P<for>for )?(?P<qty>{COUNT}) (?P<last>last )?(?P<unit>(?:orders?|sides?) of )?(?P<item>[a-z0-9' -]+?)"+TAIL)
def aliases(label):
    yield label
    if label.endswith(('ss','us','is','os','ies','s')):return
    yield label+('es' if label.endswith(('ch','sh','x','z')) else 's')

# A side counts as one only for products sold as single side portions.
SIDE_PORTIONS=frozenset({'fries','french fries','onion rings','coleslaw','potato salad','rice','beans','mashed potatoes','chips','garlic bread'})

def parse(text,labels,side_portions=SIDE_PORTIONS):
    if (not isinstance(text,str) or len(text)>300 or '\n' in text or not isinstance(labels,dict)
        or set(labels)!=set('ABC') or any(not isinstance(x,str) or not 1<=len(x)<=80 for x in labels.values())):return []
    s=norm(text).replace('’',"'")
    if re.search(r'\b(?:if|unless|without|never|not|cancel|instead|tomorrow|each|per|or|and|only|except|maybe)\b',s):return []
    m=FORM.fullmatch(s)
    if not m or (m['for'] and (not m['verb'].endswith('order') or m['party'])):return []
    qty=number(m['qty'])
    if m['unit'] and m['unit'].split()[0].endswith('s')!=(qty!=1):return []
    # Reject competing literal menu names hidden inside a unit or recipient.
    raw=s[m.start('qty'):].rstrip('.!')
    raw=re.sub(',? please$','',raw).split(' ',1)[1]
    readings=[]
    for k,v in labels.items():
        names=set(aliases(norm(v)))
        if m['unit'] and m['unit'].startswith('side') and norm(v) not in side_portions and raw not in names:continue
        if m['item'] in names or raw in names:
            cmd=['add',k,qty]
            if replay(dict.fromkeys('ABC',0),[[cmd]])[0]=='ok':
                readings.append(dict(command=cmd,quantity=m['qty'],unit=(m['unit'] or '').strip(),
                    item=m['item'],recipient=m['party'],literal=raw in names))
    return readings

def intake(text,labels):
    choices=parse(text,labels)
    return choices[0]['command'] if len(choices)==1 else None

# Closed pizza menu. This channel is explicitly an order, so a bare noun
# phrase with count is allowed. All modifiers must bind to one SKU.
SIZES=('small','medium','large')
TOPPINGS=('cheese','pepperoni','mushroom','sausage','onion','pineapple','bacon','ham','chicken','olive','tomato','spinach')
def pizza(text):
    if not isinstance(text,str) or len(text)>300 or '\n' in text:return
    s=norm(text).replace('’',"'")
    for lead in (LEAD+VERB+' ',LEAD):
        m=re.fullmatch(lead+rf"({COUNT}) (small|medium|large) ([a-z ]+?)(?: please)?[.!]?",s)
        if not m:continue
        q,size,rest=m.groups()
        if rest in ('pizza','pizzas'):return [size,None,number(q)]
        for top in TOPPINGS:
            if rest in (top+' pizza',top+' pizzas','pizza with '+top,'pizzas with '+top):
                return [size,top,number(q)]
