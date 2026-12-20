"""Post-audit candidate. Require one clear direction on unfamiliar phrasing."""
from resolver import ground,resolve
from pack_policy import norm,CUES
from lexical import classify

MARKS={
 'ADD': CUES['add']+' plus extra another include जोड़ो जोड़ जोडा टाका जास्त अजून घाला वाढवा aur badha jodo daal add',
 'SET': CUES['set']+' keep only exactly change बस सिर्फ रखना ही फक्त नेमके मिळून sirf hi rakhna',
 'SUB': CUES['sub']+' less decrease cut drop off कम हटा हटाओ निकालो घटा कमी काढा वजा घटवा hatao ghatao nikalo'}
MARKS={op:set(norm(s).split()) for op,s in MARKS.items()}

def confirmed(text,labels,packs,cart,program=None):
    args=text,labels,packs,cart
    found,why=ground(*args)
    if not found:return None,why
    key,n,words=found
    if len(words)!=len(set(words)):return None,'repeated modifier'
    directions={op for op,marks in MARKS.items() if marks.intersection(words)}
    if len(directions)>1:return None,'conflicting direction'
    known,reason=resolve(*args,'ASK')
    if known or reason!='confirm operation or item':return known,reason
    if program is None:program=classify(*args)
    if len(directions)!=1 or program.strip()!=next(iter(directions))+' '+key:
        return None,'confirm direction'
    return resolve(*args,program)

def cascade(text,labels,packs,cart,program=None):
    """Try the lexical route first. Ask for model support only on unresolved direction."""
    args=text,labels,packs,cart
    cmd,why=confirmed(*args)
    if why=='semantic':return cmd,'lexical'
    if why!='confirm direction' or program is None:return cmd,why
    # Explicit direction, SKU, and all physical checks are still required.
    return confirmed(*args,program)
