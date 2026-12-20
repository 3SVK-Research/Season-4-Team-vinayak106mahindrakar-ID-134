"""Read-only segmented order trials. Entire menu in, a single base/count or question out."""
import re
from collections import defaultdict
from functools import lru_cache
from menu_lattice import plain,canonical,match,LEAD,ASK,BLOCK,separate,index
from ask_menu import rank
from portions import COUNT

AXES=(('small','medium','large'),('hot','iced'),('mild','spicy'))
UNCERTAIN=re.compile(r"\b(?:actually|unsure|either|but|might|can’t|isn't|can't|think|should|only|possibly|additionally|versus|vs|rather|allergy|allergic)\b")
COUNT_WORD=re.compile(r'\b(?:'+COUNT+r')\b')
def blocked(text):
    return (not isinstance(text,str) or not 0<len(text)<=300 or
            re.search(r'(?:^|\s)[-.,+]\d|[\n\r;:/]|\d[.,-]\d',text)
            or BLOCK.search(plain(text)) or UNCERTAIN.search(plain(text)))

def receipt(text,menu):
    """Only for trusted POS input whose two fields have been joined by one space."""
    m=re.fullmatch(r'([1-9][0-9]{0,2}) (.+)',text)
    if not m:return
    ids=[k for k,v in menu.items() if v==m[2]]
    if len(ids)==1:return ids[0],int(m[1])

@lru_cache(maxsize=48)
def catalogue_tokens(entries):
    return [(k,canonical(plain(v))) for k,v in entries]

def variants(text,menu):
    """Only group products with the same complete stem, never a fuzzy match."""
    s=ASK.sub('',LEAD.sub('',plain(text))).removesuffix(' please')
    s=re.sub(r'^(?:a|an|the|some) ','',s)
    qty=re.match('('+COUNT+') ',s)
    if qty:s=s[qty.end():]
    stems=[canonical(s)]
    if s.endswith('s'):stems.append(canonical(s[:-1]))
    buckets=defaultdict(list)
    for k,w in catalogue_tokens(tuple(menu.items())):
        if len(w)<2:continue
        for axis in AXES:
            if w[-1] in axis and w[:-1] in stems:buckets[axis].append(k)
            elif w[0] in axis and w[1:] in stems:buckets[axis].append(k)
    return list(dict.fromkeys(k for group in buckets.values() for k in group))

def repair(s):
    # A repetition can only strengthen the same binding. Never discard a count.
    s=re.sub('^(?:which is|how about|in) ','',s)
    s=re.sub(r'^(?:can i get|i want|i need) (.+) can$',r'\1',s)
    s=re.sub(r'^(?:temperature|size) (\w+) (.+) (?:temperature|size) \1$',r'\2 \1',s)
    words=s.split()
    if len(words)>=2 and words[:len(words)//2]==words[len(words)//2:]:s=' '.join(words[:len(words)//2])
    return s

def resolve(text,menu):
    if blocked(text):return
    s=ASK.sub('',LEAD.sub('',plain(text)))
    if re.search(r'\b(?:aka|a k a)\b',s):
        before=s.split(' aka ')[0].split(' a k a ')[0]
        if re.search(r'\b(?:two|three|four|five|six|seven|eight|nine|ten|\d+)\b',before):return
    if variants(text,menu):return
    # A standalone product and two different constituents are incompatible readings.
    labels={w for _,w in catalogue_tokens(tuple(menu.items()))}
    parts=re.split(' (?:and|with) ',s)
    if len(parts)>1 and all(canonical(COUNT_WORD.sub('',x,count=1).strip()) in labels for x in parts):return
    found=match(text,menu)
    if found:return found
    simple=repair(s)
    if simple!=s and not variants(simple,menu):return match(simple,menu)
    # Allow plural inflection on the noun after a preposed category value.
    m=re.fullmatch('(?:('+COUNT+') )?([a-z]+) (.+)s',s)
    if m and any(m[2] in axis for axis in AXES):
        return match(s[:-1],menu)

def route(text,menu,source=None):
    if source!='single_order':
        return dict(base=None,question='Choose a single order turn first. Search and unknown inputs are held.')
    return inspect(text,menu)

def inspect(text,menu):
    if not isinstance(text,str) or not 0<len(text)<=300:raise ValueError('invalid length')
    result=resolve(text,menu)
    if result:return dict(base=menu[result[0]],count=result[1],question=None)
    if blocked(text):return dict(base=None,question='Please restate one item and its total count.')
    choices=variants(text,menu) or rank(text,menu)
    names=[menu[k] for k in choices]
    return dict(base=None,question=separate(names),choices=names)
