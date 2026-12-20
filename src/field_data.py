"""Synthetic wording challenge, fixed before inference. Each row has an authored oracle."""
from season_data import record,langs,write
import random
products=[
 ['kefir','mango kefir','vanilla kefir','quinoa','white quinoa','black quinoa'],
 ['सिरका','सेब सिरका','सादा सिरका','नमक','काला नमक','सेंधा नमक'],
 ['पन्हे','आंबा पन्हे','कैरी पन्हे','गूळ','सेंद्रिय गूळ','काळा गूळ'],
 ['lassi','rose lassi','sweet lassi','rajma','red rajma','white rajma']]
# Three increments, three targets, three decrements. Separate invalid requests.
language=[
 ['Could you add another Q of X please','Bump X up by Q','I would like Q more X',
  'Please keep X at Q','I want the total for X to be Q','Limit X to Q',
  'Please cut back X by Q','I want Q less of X','Deduct Q from X please',
  'Hold off on adding Q of X','Add Q of X unless sold out','Set X to Q or double that','Add Q of X and Y','Do we have Q of X?','Add about Q of X','Add Q of premium X','Remove Q at most from X','Add Q of X then undo'],
 ['X में Q और जोड़ दीजिए','कृपया X Q बढ़ा दें','मुझे Q X और देना',
  'X की कुल मात्रा Q रखना','X केवल Q रख दीजिए','मुझे X ठीक Q ही चाहिए',
  'X में से Q कम कर दीजिए','कृपया Q X हटा दें','X Q घटा देना',
  'X में Q और मत जोड़ना','अगर मिले तो X Q बढ़ाओ','X Q या उससे दोगुना रखो','X और Y दोनों Q बढ़ाओ','क्या X Q है?','X लगभग Q बढ़ाओ','खास X Q बढ़ाओ','X ज़्यादा से ज़्यादा Q घटाओ','X Q बढ़ाओ फिर वापस लो'],
 ['कृपया X आणखी Q घाला','X Q ने वाढवून द्या','मला अजून Q X हवे',
  'X चे एकूण प्रमाण Q ठेवा','X फक्त Q राहू द्या','मला X बरोबर Q पाहिजे',
  'X मधून Q कमी करून द्या','कृपया Q X काढून टाका','X Q ने कमी करा',
  'X आणखी Q घालू नका','असेल तर X Q वाढवा','X Q किंवा दुप्पट ठेवा','X आणि Y दोन्ही Q वाढवा','X Q आहे का?','X अंदाजे Q वाढवा','खास X Q वाढवा','X जास्तीत जास्त Q कमी करा','X Q वाढवा मग रद्द करा'],
 ['please X Q aur daal dena','X ko Q se badha do','mujhe Q aur X dena',
  'X ka total Q rakh dena','X sirf Q hi rakho please','mujhe X exactly Q chahiye',
  'X me se Q kam kar dena','please Q X hata do','X Q ghata dena',
  'X Q aur mat daalna','agar mile toh X Q badhao','X Q ya double rakho','X aur Y dono Q badhao','X Q hai kya?','X lagbhag Q badhao','special X Q badhao','X maximum Q kam karo','X Q badhao phir cancel karo']]
def field():
    rng=random.Random(2134)
    rows=[]
    for j,lang in enumerate(langs):
        for d in range(2):
            names=products[j][3*d:3*d+3]
            u=['ml','g'][d]
            for i,fmt in enumerate(language[j]):
                op=['add','set','sub','ask','ask','ask'][i//3]
                for t,target in enumerate([0,1,2]):
                    amount=['1.2','1.8','2.4'][t]
                    unit=[['litres','लीटर','लिटर','L'],['kg','किलो','किलो','kg']][d][j]
                    if j in (1,2) and t==1:amount='१.८'
                    msg=fmt.replace('Q',amount+' '+unit).replace('X',names[target]).replace('Y',names[(target+1)%3])
                    perm=rng.sample(range(3),3)
                    counts=rng.sample([19,22,27,29,31],3)
                    # Valid worlds at 150 and 300, or invalid at 700, missing, or wrong unit.
                    sizes=['150'+u,'300'+u] if i>=9 or (i+t)%2==0 else ['150'+u,['700'+u,'?','300'+['g','ml'][d]][t]]
                    for side,sz in enumerate(sizes):
                        packs=['200'+u,'250'+u,'350'+u]
                        packs[target]=sz
                        n=[[8,12,16],[4,6,8]][side][t]
                        command=None
                        if i<9 and sz in ('150'+u,'300'+u):
                            command=('set' if op=='set' else 'add',target,-n if op=='sub' else n)
                        group=f'field-{lang}-{d}-{i}-{t}'
                        kind=op if i<9 else ['negation','condition','alternative','multiple','question','approximate','modifier','bound','undo'][i-9]
                        rows.append(record(lang,names,packs,counts,msg,command,group,kind,side,perm))
    write('field',rows)
if __name__=='__main__':field()
