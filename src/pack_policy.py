"""Conservative single-line order parser. No access to labels or test metadata."""
import re,unicodedata,json
from fractions import Fraction
from replay import replay

UNITS={
    ('ml',1000):'litre litres liter liters l लीटर लिटर',
    ('ml',1):'ml millilitres milliliters मिलीलीटर मिली मिलिलीटर',
    ('g',1000):'kg kgs kilo kilos kilogram kilograms किलो किलोग्राम',
    ('g',1):'g gm grams gram ग्राम ग्रॅम',
    ('count',1):'pack packs packet packets bottles boxes पैकेट पाकिटे'}
SCALE={word:key for key,words in UNITS.items() for word in words.split()}
AMOUNT=re.compile(r'(?<![\w.+-])(\d{1,4}(?:\.\d{1,3})?)\s*('+'|'.join(sorted(SCALE,key=len,reverse=True))+r')(?!\w)')
CUES={'add':'add increase more और बढ़ाओ बढ़ाइए आणखी जास्त वाढवा aur badhao',
      'set':'total set कुल सिर्फ एकूण फक्त bas रखो रखिए ठेवा rakho',
      'sub':'remove reduce subtract घटाइए घटाओ कमी kam'}
FILLER=set('please i need by of in that to the के का चाहिए हवे हवीत द्या chahiye daalo karo each हर एक प्रत्येकी put डालो करा make take off'.split())
def norm(s):
    s=unicodedata.normalize('NFKC',s).casefold()
    return ' '.join(''.join(str(unicodedata.decimal(x)) if x.isdecimal() else x for x in s).split())
def decide(text,labels,packs,cart):
    """Return a proposed atomic command or a reason for requesting clarification."""
    t=norm(text)
    if not t or len(t)>300 or any(x in t for x in '/+−-;:'):return None,'unsupported input'
    t=t.rstrip('.!?।')
    hits=[]
    for k,v in labels.items():
        for m in re.finditer(r'(?<!\w)'+re.escape(norm(v))+r'(?!\w)',t):
            hits.append((m.start(),m.end(),k))
    hits=[h for h in hits if not any(i<=h[0] and j>=h[1] and (i,j)!=h[:2] for i,j,_ in hits)]
    if len(hits)!=1:return None,'identify one item'
    i,j,key=hits[0]
    rest=t[:i]+' '+t[j:]
    quantities=[]
    for m in AMOUNT.finditer(rest):
        dim,scale=SCALE[m[2]]
        quantities.append((dim,Fraction(m[1])*scale))
    words=set(AMOUNT.sub(' ',rest).replace(',',' ').split())
    ops={op for op,w in CUES.items() if words.intersection(w.split())}
    if {'make','that'}<=words:ops.add('set')
    if {'take','off'}<=words:ops.add('sub')
    if len(ops)!=1:return None,'confirm action'
    if words-FILLER-set(' '.join(CUES.values()).split()):return None,'unrecognized modifier'
    counts=[n for dim,n in quantities if dim=='count']
    measures=[(dim,n) for dim,n in quantities if dim!='count']
    if len(counts)>1 or len(measures)>1 or not quantities:return None,'confirm quantity'
    n=counts[0] if counts else 0
    if measures:
        m=re.fullmatch(r'([1-9]\d{0,5})(ml|g)',packs.get(key,'?'))
        if not m:return None,'pack size needed'
        dim,amount=measures[0]
        if dim!=m[2]:return None,'dimension mismatch'
        size=int(m[1])
        if counts:
            if not words.intersection({'each','प्रत्येकी','हर'}) or amount!=size:return None,'pack label mismatch'
        else:n=amount/size
    if n<=0 or n.denominator!=1:return None,'whole packs only'
    op=ops.pop()
    cmd=['set' if op=='set' else 'add',key,int(n)*(-1 if op=='sub' else 1)]
    if replay(cart,[[cmd]])[0]!='ok':return None,'outside basket limits'
    return cmd,'validated'
def parse(output,cart):
    try:
        p=json.loads(output)
        if not isinstance(p,list) or len(p)!=1 or not isinstance(p[0],list) or len(p[0])!=1:return None
        c=p[0][0]
        if not isinstance(c,list) or len(c)!=3 or c[0] not in ('set','add') or c[1] not in cart or type(c[2])!=int:return None
        if replay(cart,p)[0]=='ok':return c
    except (ValueError,TypeError,IndexError,RecursionError):pass
    return None
def combine(rule,model):
    """Require the model to ground the item and operation. Compute magnitude independently."""
    if rule and model and rule[:2]==model[:2] and (rule[2]>0)==(model[2]>0):return rule
    return None
