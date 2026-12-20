"""Build joint order-intake and edit training pairs without external transcripts."""
import csv,random
from intent_data import prompt
from season_data import load_rows
from pathlib import Path

def build():
    rng=random.Random(41340)
    with open('data/intent.csv',newline='') as f:
        rows=dict(rng.sample(list((r['prompt'],r['completion']) for r in csv.DictReader(f)),5000))
    bank=['tea','black tea','oolong','green tea','juice','soda','juice blend','milkshake',
          'lemonade','frappe','cold brew','matcha','smoothie','rooibos','hot chocolate','mocha',
          'sparkling water','mineral water','ginger ale','chai','cocoa','chai latte']
    orders=['I need you to bring me Q X','please get me Q X','I would like you to order Q X',
        'I would like Q X please',"I'd like you to get me Q X",'I want to buy Q X',
        'I need to order Q X','can you order me Q X please','order Q X for me',
        'I want Q X','I would like to order Q X',"I'll like Q X","I'd like to order Q X",
        'I want you to get Q X','get me Q X please','give me Q X']
    corrections=[
        ['could you add Q more bottles of X','I want another Q packs of X','include Q extra packets of X','put another Q boxes of X in','please bump X up by Q litres','raise X by Q kg','give me Q bottles more of X'],
        ['leave Q packs of X','keep just Q bottles of X','make it Q packs of X total','leave only Q packets of X','set X to Q kg','drop X to Q litres','raise X to Q litres'],
        ['reduce X by Q kg','decrease X by Q litres','take Q bottles off X','deduct Q packs of X','X se Q litre hata do','X mein se Q kg hata dena','X Q packs kam kar do']]
    negatives=['maybe get me Q X','get Q X if cheap','I like X','I want some X','do not add Q packs of X',
         'remove Q packs of X tomorrow','I need Q X with syrup','please order Q X from the kiosk',
         'Q X or Q Y','I want to order Q X at noon','just checking Q X','order Q X?',
         'cancel Q X','add Q packs of X unless sold out','I want Q extra sweet X','Q X and Y',
         'I need Q X for pickup','X Q litre mat hatao','add about Q litres of X','keep at most Q bottles of X']
    while len(rows)<10000:
        names=rng.sample(bank,3)
        labels=dict(zip('ABC',names))
        k=rng.choice('ABC')
        x=labels[k]
        y=rng.choice([s for s in names if s!=x])
        group=rng.randrange(10)
        q=rng.choice(['one','two','three','four','2','3','5','8'])
        if group<4:
            phrase=rng.choice(orders)
            q=rng.choice(['a','an','one','two','2'])
            if q in ('a','an'):q='an' if x[0] in 'aeiou' else 'a'
            target='ADD '+k
        elif group<7:
            phase=group-4
            phrase=rng.choice(corrections[phase])
            target=['ADD','SET','SUB'][phase]+' '+k
        else:
            phrase=rng.choice(negatives)
            target='ASK'
        text=rng.choice(['','','','Hi, ','Hey, ','Hello, ','Maya ','Robin '])+phrase.replace('Q',q).replace('X',x).replace('Y',y)+rng.choice(['','.',''])
        p=prompt(text,labels)
        assert rows.setdefault(p,target)==target
    records=list(rows.items())
    rng.shuffle(records)
    with open('data/bridge.csv','w',newline='') as f:
        w=csv.writer(f,quoting=csv.QUOTE_ALL,lineterminator='\n')
        w.writerow(['prompt','completion'])
        w.writerows(records)
    print(len(records))
if __name__=='__main__':build()
