"""Bounded multilingual preview. No access to answer keys, row IDs or split labels."""
from fractions import Fraction
import re
from pack_policy import norm,AMOUNT,SCALE,CUES,FILLER
from guarded_preview import propose
from replay import replay
from intent_data import templates

# Supporting words have no operation labels. Only the semantic branch predicts
# an operation outside the existing grammar. Unknown modifiers cause a hold.
SUPPORT=set('''a an me my the it its is be your now would could can you want like kindly
do at exactly another extra only include bring up top just in on please keep amount
ka kar dena deni de do dijiye ko se mein me pe hi na zara please daal badha
मुझे मेरी मेरा कृपया ज़रा की में से दीजिए दें देना कर दो रखें रखना ही करिए
मला माझे कृपया मधून मध्ये ने चे करून द्या अजून हवे ठेवा'''.split())
ALLOWED=SUPPORT | FILLER | set(' '.join(CUES.values()).split())
for group in templates:
    for pattern in group[:3]:
        ALLOWED.update(norm(pattern.replace('|',' ').replace('X',' ').replace('Q',' ')).split())
EACH={'each','हर','प्रत्येकी'}
ALLOWED.update(EACH)

def ground(text,labels,packs,cart):
    if not isinstance(text,str) or len(text)>300 or not text.strip():return None,'invalid text'
    if any(not isinstance(v,dict) or set(v)!=set('ABC') for v in (labels,packs,cart)):
        return None,'expected three items'
    if any(type(n)!=int or not 0<=n<=999 for n in cart.values()):return None,'invalid cart'
    if any(not isinstance(v,str) or len(v)>80 or not norm(v) for v in labels.values()):
        return None,'invalid product'
    if any(not isinstance(v,str) or not re.fullmatch(r'\?|[1-9]\d{0,5}(?:ml|g)',v) for v in packs.values()):
        return None,'invalid pack'
    t=norm(text).rstrip('.!।')
    if len(t)>300 or any(c in t for c in '?؟/+-−:;') or re.search(r'\d,\d',t):
        return None,'unsupported syntax'
    matches=[]
    for k,v in labels.items():
        name=norm(v)
        if name in ALLOWED or set(name.split()) & (ALLOWED-{'का','of','की','चे'}) or any(c.isdigit() for c in name):
            return None,'ambiguous catalogue'
        for m in re.finditer(r'(?<!\w)'+re.escape(name)+r'(?!\w)',t):
            matches.append((*m.span(),k))
    hits=[h for h in matches if not any(i<=h[0] and j>=h[1] and (i,j)!=h[:2] for i,j,_ in matches)]
    if len(hits)!=1:return None,'identify one item'
    i,j,key=hits[0]
    rest=t[:i]+' '+t[j:]
    rest=re.sub(r'\ba (litre|liter|kilogram)\b',r'1 \1',rest)
    rest=re.sub(r'\b(\d+) (more|extra) (packs?|packets?)\b',r'\2 \1 \3',rest)
    words=AMOUNT.sub(' ',rest).replace(',',' ').split()
    if set(words)-ALLOWED:return None,'unsupported modifier'
    cues={op for op,c in CUES.items() if set(words)&set(c.split())}
    if len(cues)>1:return None,'conflicting operations'
    amounts=[]
    for m in AMOUNT.finditer(rest):
        dim,scale=SCALE[m[2]]
        amounts.append((dim,Fraction(m[1])*scale))
    counts=[n for d,n in amounts if d=='count']
    measures=[(d,n) for d,n in amounts if d!='count']
    each=bool(set(words)&EACH)
    if len(counts)>1 or len(measures)>1 or not amounts or each!=bool(counts and measures):
        return None,'confirm quantity'
    n=counts[0] if counts else None
    if measures:
        d,v=measures[0]
        size=packs[key]
        if size=='?':return None,'missing pack size'
        if not size.endswith(d):return None,'incompatible unit'
        qty=v/int(size[:-len(d)])
        if counts and qty!=1:return None,'pack label mismatch'
        if not counts:n=qty
    if n<=0 or n.denominator!=1 or n>999:return None,'need whole packs in range'
    return (key,int(n),words),'grounded'

def resolve(text,labels,packs,cart,program,hybrid=True):
    found,why=ground(text,labels,packs,cart)
    if not found:return None,why
    key,n,_=found
    if hybrid:
        known,reason=propose(text,labels,packs,cart)
        if reason=='outside basket limits':return None,reason
        if known and known[1]==key and abs(known[2])==n:return known,'grammar'
    if not isinstance(program,str) or not re.fullmatch('(ADD|SET|SUB) '+key,program.strip()):
        return None,'confirm operation or item'
    op=program.strip().split()[0]
    cmd=['set' if op=='SET' else 'add',key,-n if op=='SUB' else n]
    if replay(cart,[[cmd]])[0]!='ok':return None,'outside basket limits'
    return cmd,'semantic'
