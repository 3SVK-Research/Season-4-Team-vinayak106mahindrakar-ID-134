"""Training-only language inventory for operation and product prediction."""
import csv,random
from season_data import train_names

def prompt(text,labels):
    return ('Classify the requested edit before pack conversion. Reply ADD, SET or SUB followed by the item ID. '
            'Use ASK for ambiguous, negated, conditional or unlisted requests. Ignore pack feasibility. '
            +', '.join(k+'='+v for k,v in labels.items())+' Customer: '+text)

templates=[
['add Q of X|increase X by Q|I want Q more of X|put in another Q of X|top X up by Q|please include an extra Q of X|X plus Q|give me Q extra X',
 'set X to Q|X should total Q|keep only Q of X|make X Q in total|change X to Q|I need exactly Q of X|bring the amount of X to Q|just Q of X please',
 'take Q off X|remove Q of X|reduce X by Q|subtract Q from X|cut X by Q|Q less X|decrease X by Q|drop Q of X',
 'do not add Q of X|if available add Q of X|add Q of X or Y|X Q?|maybe reduce X by Q|cancel that|instead of X add Q of Y|add Q of fresh X'],
['X के Q और डालो|X Q बढ़ा दो|Q X और चाहिए|X Q ज़्यादा कर दो|X में Q जोड़ो|Q X और लाओ',
 'X कुल Q कर दो|X सिर्फ Q रखना|Q X ही रखो|X बस Q चाहिए|X की मात्रा Q कर दें|X कुल मिलाकर Q रखिए',
 'X में से Q निकालो|X Q घटा दो|X Q कम करो|Q X कम चाहिए|X से Q हटा दो|X Q घटाओ',
 'X Q मत डालो|X या Y Q रखो|शायद X Q चाहिए|X Q नहीं बढ़ाना|X Q रखूँ?|X Q घटाना मत'],
['X Q वाढवा|आणखी Q X घाला|X अजून Q द्या|X Q जास्त हवे|X मध्ये Q जोडा|X आणखी Q टाका',
 'X एकूण Q करा|X फक्त Q ठेवा|Q इतकेच X हवे|X मिळून Q पाहिजे|X नेमके Q ठेवा|X Q पर्यंत ठेवा',
 'X Q कमी करा|X मधून Q काढा|Q X कमी हवे|X Q घटवा|X मधून Q वजा करा|X Q कमी द्या',
 'X Q वाढवू नका|X की Y Q ठेवा|कदाचित X Q हवे|X Q नको|X Q चालेल?|X कमी करू नका'],
['X Q aur daal do|Q X aur chahiye|X Q badha do|X mein Q jodo|X Q extra do|X Q add karna',
 'X total Q kar do|X bas Q rakho|X sirf Q chahiye|X Q hi rakhna|X ka total Q bana do|X ko Q pe set karo',
 'X Q kam kar do|X se Q hatao|X Q ghatao|X Q less karo|X mein se Q nikalo|X Q reduce karo',
 'X Q mat badhao|X ya Y Q rakho|X Q nahi chahiye|X Q add karu?|shayad Q X aur|X Q kam mat karo']]
def build():
    rng=random.Random(13420)
    rows={}
    for j,stock in enumerate(train_names):
        start=len(rows)
        while len(rows)<start+2000:
            names=rng.sample(stock,3)
            labels=dict(zip('ABC',names))
            k=rng.randrange(4)
            x,y=rng.sample(names,2)
            op=['ADD','SET','SUB','ASK'][k]
            if k==3 and rng.random()<.35:
                x=rng.choice(sorted(set(stock)-set(names)))
                if any(v in x for v in names):continue
                k=rng.randrange(3)
            s=rng.choice(templates[j][k].split('|'))
            unit=rng.choice(['ml','kg','g','L',['packs','पैकेट','पाकिटे','pack'][j],['litres','लीटर','लिटर','litre'][j]])
            q=str(rng.choice([1,2,3,4,5,6,7,8,9,10,12,15,250,750,1250,1.5,2.5]))
            if j in (1,2) and rng.random()<.5:q=q.translate(str.maketrans('0123456789','०१२३४५६७८९'))
            v=q+rng.choice([' ',' ',''])+unit
            if 'packs'==unit and rng.random()<.4:v+=' of 250 g each'
            t=s.replace('X',x).replace('Y',y).replace('Q',v)
            p=prompt(t,labels)
            a=op if op=='ASK' else op+' '+'ABC'[names.index(x)]
            assert rows.setdefault(p,a)==a
    items=list(rows.items())
    rng.shuffle(items)
    with open('data/intent.csv','w',newline='') as f:
        w=csv.writer(f,quoting=csv.QUOTE_ALL,lineterminator="\n")
        w.writerow(['prompt','completion'])
        w.writerows(items)
if __name__=='__main__':build()
