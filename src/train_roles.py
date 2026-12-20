"""Matched accept/reject pairs, identical products and independent numbers."""
import random,csv
from train_portions import prompt,make as earlier

def make():
    rng=random.Random(134140)
    rows=dict(rng.sample(list(earlier().items()),3000))
    bank=['baked ziti','samosa','rice bowl','lemon tart','grilled shrimp','miso soup',
        'fruit salad','latte','chai latte','veggie burger','green curry','apple juice','tea',
        'stew','oatmeal','brisket','chicken wrap','sandwich','spicy chicken wrap','egg roll',
        'tacos','bagels','dumplings','waffles','hot chocolate','mango shake','salmon','garlic toast']
    nums='zero one two three four five six seven eight nine ten'.split()
    while len(rows)<10000:
        l=dict(zip('ABC',rng.sample(bank,3)))
        k,j=rng.sample('ABC',2)
        x,y=l[k],l[j]
        n,p=rng.sample(range(1,11),2)
        q=rng.choice([nums[n],str(n)]+(['a'] if n==1 else []))
        party=rng.choice([nums[p],str(p)])+' people'
        lead=rng.choice(["I would like to add","I want to order","I wanted to get","I'd like to get","I wanted to order","We need","Add","Please bring me","We'd like","I'll take","Let me get","I would like","Can I get","Get me","Order"])
        hello=rng.choice(['','Hi, ','Sure, ','Well, ','Okay, ','Hello, ','Great, '])
        unit=rng.choice(['','',('order' if n==1 else 'orders')+' of '+rng.choice(['','the '])])
        body=q+' '+unit+x
        tail=rng.choice(['',' please',' for '+party,' for me',' for '+party+', please'])
        valid=rng.choice([lead+' '+body+tail,lead+' '+body+tail,body+', please',body])
        reject=rng.choice([lead+' '+x+' for '+party,lead+' '+x+' for take out for '+party,
           'I was thinking '+body,'I might want '+body,'Maybe '+valid,valid+' each',valid+' per guest',
           valid+' and '+y,valid+' without onions',lead+' '+body+' or '+y,
           'I need food for '+party+', '+lead+' '+x,lead+' '+x+' for '+party+' please',
           'Is there '+body+'?',lead+' '+body+' with extra cheese','Never add '+body,
           lead+' '+body+' for delivery tonight',lead+' '+x,valid+' actually make that '+nums[p]])
        a,b=[prompt(hello+s,l) for s in (valid,reject)]
        if a==b or a in rows or b in rows:continue
        rows[a]='ADD '+k+' '+str(n)
        rows[b]='ASK'
    return rows
if __name__=='__main__':
    with open('data/roles.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['prompt','completion'])
        w.writerows(make().items())
