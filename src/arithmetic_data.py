"""Direct model curriculum. Independent products, quantities and reference arithmetic."""
from season_data import train_names,record,langs
from intent_data import templates
import random,csv
from collections import Counter

def build():
    rng=random.Random(137821)
    rows={}
    tally=Counter()
    for j,stock in enumerate(train_names):
        for i in range(1200):
            d=i%2
            names=stock[3*d:3*d+3]
            u=['ml','g'][d]
            idx=rng.randrange(3)
            item=names[idx]
            perm=rng.sample(range(3),3)
            cart=rng.sample(range(2,30),3)
            mode=rng.choices(range(4),weights=[35,30,26,9])[0]
            op=['add','set','sub','ask'][mode]
            phrase=rng.choice(templates[j][mode].split('|'))
            size=rng.choice([50,100,125,200,250,375,500,750])
            n=rng.choice([1,2,3,4,5,6,7,8,9,10,12,16,20])
            amount=n*size
            if rng.random()<.42:amount=rng.choice([500,1000,1500,2000,2500,3000,4000])
            unit=rng.choice([[['L','litres','liter'],['लीटर'],['लिटर'],['litre','L']],
                             [['kg','kilograms'],['किलो'],['किलो'],['kg']]][d][j])
            kind=rng.choices(['measure','count','label'],weights=[73,16,11])[0]
            small=[['ml','मिलीलीटर','मिली','ml'],['g','ग्राम','ग्रॅम','g']][d][j]
            count=['packs','पैकेट','पाकिटे','pack'][j]
            v=(str(amount)+rng.choice(['',' '])+small if rng.random()<.38 else
               ('%g'%(amount/1000))+' '+unit) if kind=='measure' else f'{n} {count}'
            text=phrase.replace('X',item).replace('Y',names[(idx+1)%3]).replace('Q',v)
            if kind=='label':text+=', '+['each','हर एक','प्रत्येकी','each'][j]+f' {size} {small}'
            if rng.random()<.15:
                text=text.replace(item,['barley','जौ','जव','jau'][j])
                op='ask'
            if j in (1,2) and rng.random()<.45:text=text.translate(str.maketrans('0123456789','०१२३४५६७८९'))
            sizes=[str(rng.choice([100,250,500,750]))+u for _ in names]
            factors=[p for p in (50,100,125,200,250,300,375,400,500,750,1000) if amount%p==0 and amount//p<=32]
            first=rng.choice(factors) if kind=='measure' else size
            others=[p for p in factors if p!=first]
            second=rng.choice(others) if others and rng.random()<.62 else rng.choice([None,'wrong',333])
            for p in (first,second):
                sizes[idx]='?' if p is None else ('250'+['g','ml'][d] if p=='wrong' else str(p)+u)
                q=n if kind!='measure' else amount//p if type(p)==int and amount%p==0 else None
                if kind=='label' and p!=size:q=None
                if op=='ask' or op=='sub' and q and q>cart[idx]:q=None
                cmd=None if not q else ('set' if op=='set' else 'add',idx,-q if op=='sub' else q)
                row=record(langs[j],names,sizes,cart,text,cmd,'train',kind,0,perm)
                assert rows.setdefault(row['prompt'],row['completion'])==row['completion']
                tally[j,row['status']]+=1
    items=list(rows.items())
    rng.shuffle(items)
    with open('data/arithmetic.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['prompt','completion'])
        w.writerows(items)
    print(len(items),tally)
if __name__=='__main__':build()
