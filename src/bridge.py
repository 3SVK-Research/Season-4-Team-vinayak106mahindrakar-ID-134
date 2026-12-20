"""Strict single-item intake and corrections. Order mode requires an empty cart."""
import re
from pack_policy import norm
from proof import compile_edit
from replay import replay

NUMBER={'a':1,'an':1,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,
        'seven':7,'eight':8,'nine':9,'ten':10}
COUNT='(?:'+'|'.join(NUMBER)+r'|[1-9]\d{0,2})'
PACK=r'(?:packs?|packets?|boxes|bottles?|units?|pieces?)'
EDIT=[
    ('ADD',rf'(?:(?:i|we) (?:need|want|would like)|give me|include|add) (?:another|an extra) ({COUNT}) {PACK} of (.+)'),
    ('ADD',rf'(?:add|include|give me) ({COUNT}) (?:more |extra )?{PACK} of (.+)'),
    ('SET',rf'(?:leave|keep|make it|set) (?:just |only |exactly )?({COUNT}) {PACK} of (.+)'),
    ('SUB',rf'(?:remove|deduct|subtract|take) ({COUNT}) {PACK} (?:of|from|off) (.+)')]
# A direct request addressed to a person needs an explicit polite imperative.
REQUEST=r"(?:(?:i|we) (?:need|want|would like)|i(?:'d|'ll) like)(?: you)? to (?:order|buy|get|bring)(?: me| us)?"
DIRECT=r"(?:[a-z]{2,20} )?(?:can|could|would) you (?:please )?(?:order|get|bring) (?:me|us)"
PREFIX=r"(?:(?:i|we) (?:want|need|would like)|i'd like|i'll take|let me get|give me|order(?: me)?|get me)"
def extract(t,order_mode):
    s=norm(t).replace('’',"'").rstrip('.!').strip()
    s=re.sub(r'^(?:hi|hello|hey|okay)[,.!]?\s+','',s)
    s=re.sub(r'^please ','',s)
    polite=bool(re.search(r',? please$',s))
    s=re.sub(r',? please$','',s)
    if not order_mode:
        for op,pattern in EDIT:
            hit=re.fullmatch(pattern,s)
            if hit:return op,hit[1],hit[2]
    else:
        if re.search(r'\b(no|never|not|cancel|if|unless|instead|later|stop|maybe|only|why|when|where|how)\b',s):return
        for lead in [REQUEST,PREFIX]+([DIRECT] if polite else []):
            hit=re.fullmatch(lead+rf' ({COUNT}) (?:cup of )?(.+)',s)
            if hit:return 'ADD',hit[1],hit[2]

def candidate(text,labels,packs,cart,order_mode=False):
    if not isinstance(text,str) or len(text)>300 or any(x in text for x in ['?','؟',';','\n']):return
    if any(not isinstance(d,dict) or set(d)!=set('ABC') for d in (labels,packs,cart)):return
    if any(type(n)!=int or not 0<=n<=999 for n in cart.values()):return
    if any(not isinstance(v,str) or not norm(v) or len(v)>100 for v in labels.values()):return
    if any(not isinstance(v,str) or not re.fullmatch(r'\?|[1-9]\d{0,5}(ml|g)',v) for v in packs.values()):return
    if order_mode and any(cart.values()):return
    parsed=extract(text,order_mode)
    if not parsed:return
    op,n,item=parsed
    keys=[k for k,v in labels.items() if norm(v)==item]
    if len(keys)!=1:return
    value=int(n) if n.isdigit() else NUMBER[n]
    cmd=['set' if op=='SET' else 'add',keys[0],-value if op=='SUB' else value]
    if replay(cart,[[cmd]])[0]=='ok':return cmd

def decision(text,labels,packs,cart,order_mode=False,model=None):
    args=text,labels,packs,cart
    cmd,why=compile_edit(*args,order_mode=order_mode)
    proposed=candidate(*args,order_mode=order_mode)
    if cmd and proposed and cmd!=proposed:return None,'conflicting parses'
    if cmd:return cmd,why
    if not proposed:return None,why
    if model is None:return proposed,'explicit count'
    expected=('SET' if proposed[0]=='set' else 'SUB' if proposed[2]<0 else 'ADD')+' '+proposed[1]
    votes=model(text,labels)
    # Hold on any rival action, require a strict majority of the six encodings.
    if len(votes)==6 and votes.count(expected)>=4 and set(votes)<={expected,'ASK','INVALID'}:
        return proposed,'4B verified count'
    return None,'insufficient model support'
