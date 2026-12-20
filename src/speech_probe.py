"""Post-freeze text-only measure probe. No audio or speech recognition."""
import csv
from guarded_preview import propose
from preview_intent import preview
from collections import Counter

def cases():
    for j,lang in enumerate(['en','hi','mr','mix']):
        labels=dict(zip('ABC',[
            ['oil','sesame oil','cornmeal'],['तेल','तिल का तेल','मक्का'],
            ['तेल','तीळ तेल','मका'],['oil','til oil','makka']][j]))
        for i,n in enumerate([2,5,6,10]):
            number=[['half a','one and a quarter','one and a half','two and a half'],
                    ['आधा','सवा','डेढ़','ढाई'],['अर्धा','सव्वा','दीड','अडीच'],
                    ['aadha','sava','dedh','dhai']][j][i]
            for k in ['B','C']:
                u='ml' if k=='B' else 'g'
                v=number+' '+(['litre','लीटर','लिटर','litre'] if k=='B' else ['kilogram','किलो','किलो','kg'])[j]
                x=labels[k]
                msgs=[
                    [f'Add {v} of {x}',f'{x} {v} और डालो',f'{x} {v} वाढवा',f'{x} {v} aur daalo'],
                    [f'Please set {x} to {v}',f'{x} कुल {v} रखो',f'{x} एकूण {v} ठेवा',f'{x} total {v} rakho'],
                    [f'Remove {v} of {x}',f'{x} {v} घटाओ',f'{x} {v} कमी करा',f'{x} {v} kam karo'],
                    [f'Please add roughly {v} of {x}',f'{x} करीब {v} बढ़ाओ',f'{x} साधारण {v} वाढवा',f'{x} kareeb {v} aur daalo'],
                    [f'Never add {v} of {x}',f'{x} {v} मत डालना',f'{x} {v} वाढवू नये',f'{x} {v} add nahi karna']]
                for action,variants in enumerate(msgs):
                    for size in [250,333]:
                        packs={'A':'100ml','B':'250ml','C':'250g'}
                        packs[k]=str(size)+u
                        cmd=None
                        if action<3 and size==250:cmd=[['add','set','add'][action],k,-n if action==2 else n]
                        yield lang,variants[j],labels,packs,{'A':3,'B':11,'C':13},cmd

def score():
    counts=Counter()
    with open('../assets/spoken.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['lang','text','catalogue','packs','cart','reference','old','new','reason'])
        for lang,t,l,p,c,g in cases():
            old=propose(t,l,p,c)[0]
            result=preview(t,l,p,c)
            new=result['command']
            w.writerow([lang,t,l,p,c,g,old,new,result['reason']])
            counts['total']+=1
            counts['actionable']+=int(bool(g))
            for name,cmd in [('old',old),('new',new)]:
                counts[name+' correct']+=int(cmd==g)
                counts[name+' wrong previews']+=int(bool(cmd) and cmd!=g)
    print(counts)
if __name__=='__main__':score()
