"""Challenge policy with noise, modifiers, pack changes and novel item names."""
import csv,itertools
from collections import Counter
from proof import compile_edit
from confirmed import cascade
from spoken import spoken
V=[
('en',['water','coconut water','sparkling water'],'L',[
'Raise X by Q','Please increase X by Q','Add another Q of X','I need the total of X to be Q','Adjust X to Q','Cap X at Q','Lower X by Q','Subtract Q from X','Take Q off X'],[
'Add Q of X unless I already have some','Add Q of X less','Add Q of X if possible','I might add Q of X','Add Q of organic X','Add Q of X or Y','Add Q of X instead of Y','Set X to about Q','Add Q of X each','Remove Q of X later','Add Q of X?','Don’t add Q of X']),
('hi',['पानी','नारियल पानी','ठंडा पानी'],'लीटर',[
'X में Q जोड़ दो','X Q और डाल दीजिए','Q X और दीजिए','X बस Q चाहिए','X कुल Q रखिए','X की मात्रा Q रखना','X में से Q निकाल दो','Q X हटा दीजिए','X Q कम कर दो'],[
'X Q और मत डालो','X Q कम नहीं करना','X Q या Y','X कम से कम Q रखिए','X Q और डालना था','X शायद Q चाहिए','X Q घटाओ फिर बढ़ाओ','ताज़ा X Q बढ़ाओ','X Q घटाओ?','X Q बढ़ाओ अगर सस्ता है','X करीब Q रखो','X Q कल चाहिए']),
('mr',['पाणी','नारळ पाणी','गरम पाणी'],'लिटर',[
'अजून Q X घाला','X आणखी Q हवे','कृपया X Q वाढवा','X नेमके Q ठेवा','X एकूण Q करा','X फक्त Q पाहिजे','X मधून Q वजा करा','Q X कमी करा','कृपया X Q कमी करा'],[
'X Q वाढवू नका','X Q कमी नको','X किंवा Y Q घाला','X Q वाढवा का?','X Q वाढवा पण उद्या','X जवळपास Q ठेवा','X Q वाढवा आणि कमी करा','ताजे X Q वाढवा','X किमान Q ठेवा','X Q कमी करायचे होते','X Q वाढवा जर मिळाले तर','X Q असू द्या का']),
('mix',['pani','nariyal pani','thanda pani'],'litre',[
'X Q aur jod do','X ko Q badha dena','Q aur X chahiye','X bas Q chahiye','X ka total Q kar do','X sirf Q rakh dena','X se Q hata do','Q X nikaal dena','X Q kam kar do'],[
'X Q kam mat karo','X Q abhi nahi','X Q add karo agar hai','X Q aur ya Y','X Q minimum rakho','X Q kal add karo','X Q kam karo?','X Q aur add karo phir undo','X almost Q rakho','fresh X Q badhao','X Q ghatao nahi','X Q kam ya zyada'])]
def cases():
    for lang,names,unit,good,bad in V:
        for i,fmt in enumerate(good+bad):
            for target in [0,1]:
                for amt,n in [('0.875',7),('1.375',11)]:
                    q=fmt.replace('X',names[target]).replace('Y',names[2]).replace('Q',amt+' '+unit)
                    for size in ['125ml','200ml','125g','?']:
                        labels=dict(zip('ABC',names))
                        k='ABC'[target]
                        packs=dict.fromkeys(labels,'250ml')
                        packs[k]=size
                        cart=dict(zip('ABC',[15,17,21]))
                        expected=None
                        if i<9 and size=='125ml':
                            expected=['set' if 3<=i<6 else 'add',k,-n if i>=6 else n]
                        yield (q,labels,packs,cart),expected,lang,i
def run():
    stats=Counter()
    with open('../assets/hard.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['lang','phrase','request','labels','packs','cart','expected','old','new','reason'])
        for args,ref,lang,i in cases():
            t,l,p,c=args
            old=cascade(spoken(t,l),l,p,c)[0]
            new,why=compile_edit(*args)
            w.writerow([lang,i,*args,ref,old,new,why])
            stats['n']+=1
            stats['actionable']+=int(bool(ref))
            for k,cmd in [('old',old),('new',new)]:
                stats[k+' served']+=int(bool(cmd) and cmd==ref)
                stats[k+' wrong']+=int(bool(cmd) and cmd!=ref)
    print(stats)
if __name__=='__main__':run()
