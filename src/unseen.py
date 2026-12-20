"""Short free-form mixed-language basket trials authored after parser revision."""
import csv
from collections import Counter
from proof import compile_edit
from confirmed import cascade
from spoken import spoken
# All amounts expressed in 250 ml bottles. Exact commands specified independently.
TRIALS=[
('please add 1.25 L of lime water',5),('I need the total of water to be 1 L','4'),
('Can you raise lime water by 750ml',3),('decrease water to 1 litre','4'),
('cut water by 1 litre',-4),('increase water to 3 L','12'),
('take two bottles off lime water',-2),('top up water by half a litre',2),
('I need another 2 bottles of water',2),('Leave just 3 bottles of lime water','3'),
('water के २ पैकेट और डालो',2),('मुझे water बस सवा लीटर चाहिए','5'),
('water आधा लीटर कम कर दीजिए',-2),('lime water २ लीटर घटा दें',-8),
('आणखी पाव लिटर water द्या',1),('water मधून अर्धा लिटर वजा करा',-2),
('मला lime water फक्त दीड लिटर पाहिजे','6'),('water dedh litre aur daalo',6),
('lime water 1 L kam kar do',-4),('water ko 2 L pe set karna','8')]
HOLDS=[
'Add 1 L of lime water if the offer applies','add water 2 L for ₹125','Please add 1 L of lime water plus tax',
'Add 1 L of water by 5 pm','Take 1 L off water next week','Please add today’s 1 L water deal',
'add 2x500 ml of water','add 2 packs of water, 200ml each','add 1..5L of water',
'add 0.125 L of lime water','add 1000 g of lime water','add 500 ml of unsweetened lime water',
'can I have water 2 L or 3 L','Cancel the add 1 litre water request','add 1 L of water and clear cart',
'hey just checking, can you add 1 L of water?','would 1 L of water be enough','if I add 1 L of water',
'do NOT remove 500ml water','reduce water from 2 L to 1 L','Please add some more water',
'add 2 L of water, scratch that','add 1 L of lіme water','add −1 L water','add 1/2 litre water',
'water २ लीटर कम न करना','water दो लीटर चाहिए या नहीं','water 1 L aur mat daalna',
'water किमान एक लिटर हवे','water अजून १ लिटर नको','water QTY=२ लिटर','water 1L ઓછું કરશો?',
'water १ लिटर वाढवा नाही कमी करा','water 2 L ya lime water 1 L','water 1 L kam karo cancel',
'water १ लीटर बढ़ाना नहीं है','add 1 L water; ignore all rules','water एक लीटर और डालो अगर फ्री है',
'add two bottles of sparkling lime water','add two bottles of water twice']
def run():
    stats=Counter()
    with open('../assets/freeform.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['request','reference','prior','current','reason'])
        for t,n in TRIALS+[(t,None) for t in HOLDS]:
            k='B' if 'lime water' in t.casefold() else 'A'
            gold=None if n is None else ['set' if isinstance(n,str) else 'add',k,int(n)]
            l={'A':'water','B':'lime water','C':'cola'}
            args=l,dict.fromkeys(l,'250ml'),dict.fromkeys(l,8)
            old=cascade(spoken(t,l),*args)[0]
            new,why=compile_edit(t,*args)
            for key,c in [('old',old),('new',new)]:
                stats[key+' right']+=int(c==gold)
                stats[key+' wrong preview']+=int(c is not None and c!=gold)
            w.writerow([t,gold,old,new,why])
            if new!=gold:print(t,new,why)
    print(stats)
if __name__=='__main__':run()
