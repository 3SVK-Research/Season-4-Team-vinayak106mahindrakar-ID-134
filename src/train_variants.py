"""Paired menu interventions. No benchmark or customer data are read."""
import csv,random
from train_portions import prompt

def make():
    r=random.Random(134141)
    menus=[
        ('Hot','Iced','mint tea|rose tea|cocoa latte|cafe mocha|matcha tea|espresso|chicory coffee|milk tea|ginger brew|vanilla mocha'),
        ('Small','Large','onion pizza|tomato pie|basil flatbread|lemonade|pepper burger|chicken roll|corn chowder|tomato soup|fish plate|pasta bowl'),
        ('Mild','Spicy','chickpea stew|pepper tofu|red lentils|lentil soup|ginger chicken|vegan noodles|coconut rice|bean taco|black bean wrap|paneer curry')]
    bank=[x for a,b,items in menus for x in items.split('|')]
    words='zero one two three four five six seven eight nine'.split()
    rows={}
    while len(rows)<10000:
        a,b,items=r.choice(menus)
        if r.randrange(2):a,b=b,a
        x=r.choice(items.split('|'))
        y,z=r.sample([v for v in bank if v!=x],2)
        k,j,h=r.sample('ABC',3)
        n=r.choice([1,1,1,1,1,1,1,2,3,4,5,6,7,8,9])
        count=r.choice([str(n)+' ',words[n]+' ']+(['','','a ','the '] if n==1 else []))
        lead=r.choice(['','Then ','Well, ','And then ','Yeah, ','Um, ','Okay, ','Sure, '])
        lead+=r.choice(['','Can I get ',"I'd like ",'I need ','May I have ','Let me get ',"I'll do ",'Can I also get ','I want '])
        end=r.choice(['','?',' please.','.',', please'])
        qa=r.choice([a+' '+x,x+' '+a,x+', '+a])
        l={k:x+' ('+a+')',j:x+' ('+b+')',h:y}
        l=dict(sorted(l.items()))
        mode=r.randrange(5)
        t=lead+count+qa+end
        neg=lead+count+x+end
        change=l.copy()
        ans='ASK'
        if mode==0:
            # Identical turn, different menus. A resolved label becomes ambiguous.
            change=l
            l={**l,k:x,j:z}
            t=neg
        elif mode==1:
            neg=r.choice(['Maybe '+t,t+' each','Cancel '+t,t+' or '+y,t+' without salt',t+' for each guest',t+' and '+y,
                          lead+x+' for '+str(r.randint(2,8))+' people','If available '+t,'Do you sell '+x+'?'])
        elif mode==2:
            neg=t
            change={**l,k:z}
        elif mode==3:
            l={**l,k:x,j:z}
            change=l
            t=lead+count+x+end
            neg=r.choice([t+' and '+y,t+' or '+z,'I might get '+t,'Never add '+t,lead+x+' for five people',lead+count+qa+end])
        p,q=prompt(t,l),prompt(neg,change)
        if p==q or p in rows or q in rows:continue
        rows[p]=f'ADD {k} {n}'
        rows[q]=ans
    return rows

if __name__=='__main__':
    with open('data/variants.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['prompt','completion'])
        w.writerows(make().items())
