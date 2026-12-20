"""Base-item evidence for segmented order turns only. No write access."""
from collections import defaultdict
from functools import lru_cache
import re,unicodedata
from ask_menu import rank
from portions import COUNT,number

# Equivalences are menu independent. Never drop a variant axis (size, heat, temperature).
EQUIV = {
    'barbecue':'bbq','barbeque':'bbq','hamburger':'burger','filet':'fillet',
    'omelet':'omelette','sub':'sandwich','cubano':'cuban sandwich',
    'bianca':'white','quattro formaggi':'four cheese pizza','cocoa':'hot chocolate',
    'today\'s soup':'soup of the day','nacho':'nachos','hash brown':'hash browns',
    'margarita pizza':'margherita pizza','bread with garlic':'garlic bread',
    'four piece':'4 piece','fish fillet sandwich':'fish sandwich',
    'regular pizza':'plain pizza','cheese sandwich':'grilled cheese',
    'cheese blend pizza':'four cheese pizza','bacon pasta':'spaghetti carbonara',
    'meatball pasta':'spaghetti and meatballs','plant burger':'veggie burger',
    'cob salad':'cobb salad','mahi mahi':'mahi',
}
LEAD=re.compile(r'^(?:(?:oh|now|hey|thank you|um|uh|hi|hello|well|then|yeah|yes|okay|ok|sure|great|all right|alright|and|also|wonderful) ){0,6}')
ASK=re.compile(r"^(?:(?:can|may|could) (?:i|we) (?:(?:please|also) )?(?:get|have|do|order)|(?:i|we)(?:'d| would) (?:also )?like(?: to (?:get|order|have|add))?|i(?:'ll| will) (?:just )?(?:take|get|have|do)|(?:i|we) (?:want|need|am going to need|get|wanna get|would like to order)|i'm gonna (?:need|get)|(?:let me|lemme) (?:have|get|do)|how about|want to get|along with|give me|please add|add|do) ")
BLOCK=re.compile(r"\b(?:no|none|not|or|if|maybe|change|thinking|cancel|never|without|instead|except|unless|per|each|people|person|skip|remove|later|another|extra|before|after|don't|dont|minus)\b")
def plain(s):
    s=unicodedata.normalize('NFKD',s.casefold().replace('’',"'").replace('&',' and '))
    s=''.join(c for c in s if not unicodedata.combining(c))
    return ' '.join(re.sub(r'[.,!()?-]',' ',s).split())

def canonical(s):
    for source,target in EQUIV.items():
        s=re.sub(r'\b'+re.escape(source)+r'\b',target,s)
    return tuple(s.split())

def forms(s):
    yield s
    if s.endswith('s') and not s.endswith(('ss','us','is')):yield s[:-1]
    elif not s.endswith('s'):yield s+'s'

@lru_cache(maxsize=64)
def index(entries):
    hits=defaultdict(set)
    for k,label in entries:
        name=plain(label)
        for v in forms(name):
            words=canonical(v)
            hits[words].add(k)
            # A preposed variant may follow the item or appear in a parenthetical.
            if len(words)>1 and words[-1] in {'small','medium','large','hot','iced','mild','spicy'}:
                hits[words[-1:]+words[:-1]].add(k)
            if 'and' in words:
                hits[tuple('with' if x=='and' else x for x in words)].add(k)
            if len(words)==2 and words[-1] in {'pizza','taco','sandwich','quesadilla','burger','salad'}:
                hits[words[::-1]].add(k)
            # Limited ellipsis, with ambiguity checked against the entire menu.
            if len(words)>1 and words[0] in {'fresh','classic','crispy','grilled','western','key','buttermilk','fountain','chocolate'}:
                hits[words[1:]].add(k)
            if len(words)>1 and words[-1] in {'plate','soup'}:
                hits[words[:-1]].add(k)
            if len(words)>2 and words[-2]=='with':
                hits[words[:-2]].add(k)
            if len(words)==3 and words[1]=='pot':
                hits[words[::2]].add(k)
    return hits

def match(text,menu):
    if not isinstance(text,str) or not 0<len(text)<=300 or re.search(r'(?:^|\s)[-.,]\d|[\n\r;:/]|\d[.,-]\d',text):return
    s=plain(text)
    if BLOCK.search(s) or not re.fullmatch("[a-z0-9' ]+",s):return
    s=ASK.sub('',LEAD.sub('',s)).removesuffix(' thank you').removesuffix(' please').removesuffix(' too')
    s=re.sub(r" (?:is what i need|that's for my (?:husband|wife|friend))$",'',s)
    if re.search(r"\b(?:and|with)\b",s):
        labels={plain(x) for x in menu.values()}
        if all(part.removeprefix('a ') in labels for part in re.split(' (?:and|with) ',s)):
            return
    # An explicit alias marker names the intended menu expression.
    if ' aka ' in s or ' a k a ' in s:
        left,s=re.split(' (?:aka|a k a) ',s,maxsplit=1)
        if re.search(r'\b(?:and|with|two|three|four|five|six|seven|eight|nine|ten|\d+)\b',left):return
        if canonical(left) in index(tuple(menu.items())):return
    s=re.sub(r'^(?:the|an?|some) ','',s)
    s=re.sub(r' (?:size|temperature|spice level) (small|medium|large|hot|iced|mild|spicy)$',r' \1',s)
    s=s.replace(' and a ',' and ')

    hits=index(tuple(menu.items()))
    readings=set()
    readings.update((k,1) for k in hits.get(canonical(s),()))
    if s.endswith(' fillet'):
        readings.update((k,1) for k in hits.get(canonical(s.removesuffix(' fillet')),()))
    parts=s.split()
    if len(parts)>=4 and parts[:len(parts)//2]==parts[len(parts)//2:]:
        readings.update((k,1) for k in hits.get(canonical(' '.join(parts[:len(parts)//2])),()))
    m=re.fullmatch('('+COUNT+') (.+)',s)
    if m:
        readings.update((k,number(m[1])) for k in hits.get(canonical(m[2]),()))
    if len(readings)==1:return next(iter(readings))

def inspect_turn(text,menu):
    result=match(text,menu)
    if result:
        return dict(base=menu[result[0]],count=result[1],question=None)
    if BLOCK.search(plain(text)):
        return dict(base=None,question="Please restate a single item with its total count.")
    candidates=rank(text,menu)
    names=[menu[k] for k in candidates]
    return dict(base=None,question=separate(names),choices=names)

def separate(names):
    """Minimise worst-case surviving menu size for one categorical question."""
    axes={'size':('small','medium','large'),'temperature':('hot','iced'),
          'spice level':('mild','medium','spicy')}
    splits=[]
    for axis,values in axes.items():
        groups=[set(plain(name).split()).intersection(values) for name in names]
        if not groups or any(len(g)!=1 for g in groups):continue
        sizes={v:sum(v in g for g in groups) for v in values if any(v in g for g in groups)}
        if len(sizes)>1:
            splits.append((max(sizes.values()),axis,', '.join(sizes)))
    if splits:
        _,axis,choices=min(splits)
        return f"Which {axis} did you mean ({choices}), or another item?"
    return "Which exact item and how many? Other items are welcome."
