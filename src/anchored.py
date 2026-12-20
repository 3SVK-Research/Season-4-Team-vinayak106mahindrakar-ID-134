"""Optional support for a single product in a segmented spoken turn."""
import re
from turn_guard import blocked,variants,plain,canonical,catalogue_tokens
from menu_lattice import index

def anchor(t,menu):
    """Demand a contiguous full label and account for every surrounding word."""
    if blocked(t) or variants(t,menu):return
    s=plain(t)
    if re.search(r'\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|dozen|pair|both|twice|double|triple|half|each|more|another|plus)\b|\d',s):return
    words=canonical(s)
    entries=tuple(menu.items())
    hits=index(entries)
    candidates=set()
    for k,name in catalogue_tokens(entries):
        if not name or hits.get(name)!={k}:continue
        for i in range(len(words)-len(name)+1):
            if words[i:i+len(name)]!=name:continue
            left,right=words[:i],words[i+len(name):]
            if variants(menu[k],menu):continue
            # Reject a compound that can also be read as separate products.
            if any(name[:j] in hits and name[j+1:] in hits for j,w in enumerate(name) if w in ('and','with')):continue
            if not licensed(left,right,name,hits):continue
            candidates.add(k)
    if len(candidates)==1:return next(iter(candidates)),1

def licensed(left,right,name,hits):
    prefix=' '.join(left)
    prefix=re.sub(r'^(?:(?:yes|okay|then|and|well|um|uh|yeah) )+','',prefix+' ').strip()
    prefix=re.sub(r"^(?:(?:can i get|let me get|i said|it's called|it's also|that would be|i mean|we'll get) )?(?:a |the |your )?",'',prefix+' ').strip()
    suffix=' '.join(right)
    if not prefix and suffix in ('','please','can'):return True
    # A partial noun phrase may be refined by a longer, unique name.
    partial=tuple(prefix.split())
    if partial and len(partial)<len(name) and partial not in hits and suffix in ('','please'):
        if partial==name[:len(partial)] or partial==name[-len(partial):]:return True
    return False

def supported(t,menu,votes):
    if len(votes)!=3 or len(set(votes))!=1 or not votes[0]:return
    if anchor(t,menu)==votes[0]:return votes[0]
