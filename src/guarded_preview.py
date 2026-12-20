"""Post-audit preview interface. No checkout, purchases, or writes."""
import re
from pack_policy import norm,decide

def propose(text,labels,packs,cart):
    if not isinstance(text,str) or len(text)>300:return None,'invalid request'
    if not isinstance(cart,dict) or not cart or any(type(v)!=int or not 0<=v<=999 for v in cart.values()):
        return None,'invalid basket'
    if set(labels)!=set(cart) or set(packs)!=set(cart):return None,'incomplete catalogue'
    if any(not isinstance(x,str) or not norm(x) for x in [*labels.values(),*packs.values()]):return None,'empty item or pack'
    t=norm(text)
    if '?' in t or '؟' in t:return None,'confirm question before editing'
    if any(re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',norm(v)) for v in labels.values()
           for w in ['please','just','more','extra','only','each','of','put','bring','need','top','up','add','set','total']):
        return None,'ambiguous product wording'
    t=re.sub(r'\btop up\b','add',t)
    t=re.sub(r'\bbring (.+) to (?=\d)',r'set \1 to ',t)
    t=re.sub(r'\ba (litre|liter|kilogram)\b',r'1 \1',t)
    t=re.sub(r'\b(\d+) (more|extra) (packs?|packets?)\b',r'\2 \1 \3',t)
    t=re.sub(r'\bextra\b','more',t)
    t=re.sub(r'^just (?=\d+ packs? of )','total ',t)
    t=re.sub(r'\btotal (\d+ packs? of .+) in total$',r'total \1',t)
    t=re.sub(r'\bka total\b','total',t)
    # "more" and "put in" carry the same add semantics in this count grammar.
    t=re.sub(r'\bput in more\b','add',t)
    if 'each' in t and not re.search(r'\b(?:packs?|packets?|bottles?|boxes)\b',t):
        return None,'confirm package count'
    return decide(t,labels,packs,cart)
