"""Compile a single edit, test it under alternative catalogues and explain the result."""
from fractions import Fraction
import re
from pack_policy import norm,AMOUNT,SCALE
from resolver import ground
from spoken import spoken
from confirmed import cascade
from replay import replay

# The grammar matches the entire delexicalized utterance. Unknown adjectives
# cannot disappear between an operator and an embedded product name.
PATTERNS={
 'ADD':[
 r'(?:bump|raise|increase|top) x (?:up )?by q',r'(?:add|put in|include) (?:another |an extra )?q (?:of )?x',
 r'(?:i (?:want|would like) )?q (?:extra|more) (?:of )?x',
 r'x (?:में )?q (?:और )?(?:जोड़|बढ़ा|डाल)(?: दें| देना| दो| दीजिए| दीजिये| दीजिएगा)?',
 r'q x और (?:देना|दीजिए|दो)',r'x q (?:ने )?(?:वाढवा|वाढवून द्या|जास्त द्या)',
 r'(?:अजून|आणखी) q x (?:घाला|हवे|द्या)',r'x (?:अजून|आणखी) q (?:घाला|हवे|द्या)',
 r'x (?:ko )?q (?:se )?(?:aur )?(?:badha|daal|jod)(?: do| dena| dijiye)?',r'q aur x (?:dena|chahiye)'],
 'SUB':[
 r'(?:cut|reduce|decrease|lower) (?:back )?x (?:down )?by q',r'(?:deduct|take|subtract|remove) q (?:from|off|of) x',
 r'(?:i (?:want|would like) )?q (?:less|fewer) (?:of )?x',
 r'(?:x (?:में से )?q|q x) (?:कम कर|हटा|घटा|निकाल)(?: दो| देना| दें| दीजिए)?',
 r'(?:x (?:मधून )?q|q x) (?:ने )?(?:काढून टाका|कमी करा|कमी करून द्या|वजा करा)',
 r'(?:x (?:me(?:in)? se )?q|q x) (?:kam kar|hata|ghata|nikaal)(?: do| dena| dijiye)?'],
 'SET':[
 r'(?:i (?:want|need) )?(?:the )?(?:amount|total|quantity) (?:of|for) x to be q',
 r'(?:keep|set|change|bring|adjust) x (?:at|to) q(?: in total)?',r'x (?:should be|should total) q',
 r'x (?:की )?(?:कुल )?मात्रा q (?:रखना|रखिए|कर दीजिए)',r'x (?:केवल|सिर्फ|कुल) q (?:रख दीजिए|रखिए|रखो|चाहिए)',
 r'x (?:ठीक|बस) q (?:ही )?चाहिए',r'x (?:चे )?एकूण (?:प्रमाण )?q (?:ठेवा|करा)',
 r'x (?:फक्त|बरोबर|नेमके) q (?:राहू द्या|पाहिजे|ठेवा)',r'x (?:ka )?(?:total|sirf|bas|exactly) q (?:hi )?(?:rakho|rakh dena|chahiye|kar do)'],
 'CAP':[r'(?:limit|cap) x (?:at|to) q']}
PATTERNS={op:re.compile(norm('|'.join(ps))) for op,ps in PATTERNS.items()}
# Order mode is explicitly opt-in. A bare coffee preference cannot mutate a cart.
def order(text,labels):
    s=norm(text).replace('’',"'").rstrip('.!').replace(',',' ')
    s=' '.join(s.split())
    s=re.sub(r'^(?:(?:hey|hi|hello|yes|yeah|okay|well|then)[.!]? )+','',s)
    s=re.sub(r' please$','',s)
    start=r"(?:(?:i|we) (?:want|need|would like)|i'd like|i'll (?:just )?take|let me get|give me|order)"
    s=re.fullmatch(start+r' (?:(?:to )?(?:order|buy|get) )?(a|an|one|two|three|[1-9]) (?:cup of )?(.+)',s)
    if not s:return None
    keys=[k for k,name in labels.items() if norm(name)==s[2]]
    if len(keys)!=1:return None
    n={'a':1,'an':1,'one':1,'two':2,'three':3}.get(s[1])
    return ['add',keys[0],n or int(s[1])]

def slots(t,labels):
    # Use reserved sentinels to prevent literal x or q from acting as a slot.
    if re.search(r'(?<!\w)[xq](?!\w)',t):return None
    candidates=[]
    for k,v in labels.items():
        for m in re.finditer(r'(?<![\w\u0900-\u097f])'+re.escape(norm(v))+r'(?![\w\u0900-\u097f])',t):
            candidates.append((*m.span(),k))
    hits=[h for h in candidates if not any(i<=h[0] and j>=h[1] and (i,j)!=h[:2] for i,j,_ in candidates)]
    if len(hits)!=1:return None
    i,j,key=hits[0]
    rest=t[:i]+'x'+t[j:]
    measures=list(AMOUNT.finditer(rest))
    if len(measures)!=1:return None
    frame=AMOUNT.sub('q',rest)
    frame=re.sub(r'^(?:please|kindly|could you|can you|कृपया|मुझे|मला|mujhe) ','',frame)
    frame=re.sub(r' please$','',frame)
    return key,measures[0],frame

def compile_edit(text,labels,packs,cart,program=None,order_mode=False):
    if not isinstance(text,str) or len(text)>300:return None,'invalid request'
    if any(not isinstance(d,dict) or set(d)!=set('ABC') for d in (labels,packs,cart)):
        return None,'invalid catalogue'
    if any(not isinstance(v,str) or not norm(v) for v in labels.values()):return None,'invalid label'
    if any(type(v)!=int or not 0<=v<=999 for v in cart.values()):return None,'invalid basket'
    if any(not isinstance(v,str) or not re.fullmatch(r'\?|[1-9]\d{0,5}(?:ml|g)',v) for v in packs.values()):return None,'invalid pack'
    if order_mode and not any(cart.values()):
        cmd=order(text,labels)
        if cmd:return cmd,'explicit count'
    t=spoken(text,labels)
    surface=norm(t).rstrip('.!।')
    if re.search(r'(?:\d[,.]\s+\d|\b(?:not|never|unless|mat|na|nahi|if|or|approximately|about|roughly|instead)\b)',surface):
        return None,'qualifier'
    parsed=slots(surface,labels)
    if parsed:
        key,m,frame=parsed
        # "Reduce to" specifies a target. Do not silently reinterpret it as a delta.
        target=re.fullmatch(r'(increase|raise|reduce|decrease|lower|cut) x (?:down |up )?to q',frame)
        if target:
            found,why=ground('add '+m[0]+' of '+labels[key],labels,packs,cart)
            if not found or found[0]!=key:return None,why
            n=found[1]
            up=target[1] in ('increase','raise')
            if (n<cart[key] if up else n>cart[key]):return None,'target contradicts direction'
            return ['set',key,n],'directional target'
        terms=set(frame.split())
        if 'to q' in frame and terms.intersection({'increase','reduce','remove','add','lower','subtract','decrease','more','less'}):
            return None,'target or delta'
        if 'by' in terms and terms.intersection({'set','keep','total','only'}):
            return None,'target or delta'
        ops=[op for op,rx in PATTERNS.items() if rx.fullmatch(frame)]
        if len(ops)==1:
            op=ops[0]
            canonical='add '+m[0]+' of '+labels[key]
            found,why=ground(canonical,labels,packs,cart)
            if not found or found[0]!=key:return None,why
            n=found[1]
            if op=='CAP' and cart[key]<n:return None,'cap is not an increase'
            cmd=['set' if op in ('CAP','SET') else 'add',key,-n if op=='SUB' else n]
            if replay(cart,[[cmd]])[0]!='ok':return None,'outside basket limits'
            return cmd,'composition '+op
    return cascade(t,labels,packs,cart,program)

def explain(text,labels,packs,cart,program=None):
    if isinstance(program,list):
        from witness import recover
        cmd,route=recover((text,labels,packs,cart),program)
    else:cmd,route=compile_edit(text,labels,packs,cart,program)
    if not cmd:return dict(command=None,route=route,after=None)
    op,k,n=cmd
    after=replay(cart,[[cmd]])[1]
    assert after[k]==(n if op=='set' else cart[k]+n)
    assert all(after[j]==cart[j] for j in cart if j!=k)
    return dict(command=cmd,route=route,after=after,delta=after[k]-cart[k],
                inverse=['set',k,cart[k]],before=cart.copy())

def rollback(current,receipt):
    if not receipt.get('command') or current!=receipt['after']:raise ValueError('stale preview')
    restored=replay(current,[[receipt['inverse']]])[1]
    if restored!=receipt['before']:raise ValueError('inconsistent undo')
    return restored
