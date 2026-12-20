"""Bind a complete literal SKU without deleting punctuation from the request."""
import re
from roles import START,END,norm,number,resolve
from replay import replay

def decisions(t,l):
    a=resolve(t,l)
    if not isinstance(t,str) or len(t)>300 or any(x in t for x in '\r\n;?'):return []
    if not isinstance(l,dict) or set(l)!=set('ABC') or any(not isinstance(v,str) or not 1<=len(v)<=80 for v in l.values()):return []
    s=norm(t).replace('’',"'")
    out={tuple(x['command']):x for x in a}
    for k,v in l.items():
        name=norm(v).replace('’',"'")
        if not re.search(r'["&+,./()#%:]',name) or not re.search('[a-z]',name):continue
        if re.search(r'\b(then|or|if|without|cancel|instead|add|except|not|each|per)\b',name):continue
        if any(norm(x) in name for j,x in l.items() if j!=k and norm(x)!=name):continue
        for hit in re.finditer('(?<= )'+re.escape(name),s):
            left,right=s[:hit.start()],s[hit.end():]
            m=START.fullmatch(left)
            if not m or not END.fullmatch(right):continue
            if not m['verb'] and not (m['unit'] and left.startswith(m['n']+' ')):continue
            qty=number(m['n'])
            if m['unit'] and m['unit'].endswith('s')!=(qty!=1):continue
            cmd=['add',k,qty]
            if replay(dict.fromkeys('ABC',0),[[cmd]])[0]=='ok':
                out[tuple(cmd)]=dict(command=cmd,mode='literal product',quantity=m['n'],unit=m['unit'],party=None,
                    item=name,before=left.strip(),after=right.strip(),span=list(hit.span()),normalized=s)
    return list(out.values())
def preview(t,l):
    a=decisions(t,l)
    return a[0]['command'] if len(a)==1 else None
