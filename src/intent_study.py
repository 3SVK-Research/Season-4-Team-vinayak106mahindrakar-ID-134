"""Reproduce scores from prompt-keyed predictions without any inference dependencies."""
import csv,json,sys
from pathlib import Path
from collections import Counter,defaultdict
from evaluate import inspect_result,load_rows
from intent_data import prompt
from intent_predict import inputs
from resolver import resolve
from guarded_preview import propose
from lexical import classify
from confirmed import confirmed,cascade
from replay import replay

def predictions(mode):
    rows=load_rows('results/'+mode+'-programs.jsonl')
    outputs={r['prompt']:r['output'] for r in rows}
    assert len(outputs)==len(rows)
    return outputs

def validate():
    train=set()
    for name,n in [('intent',8000),('arithmetic',9600)]:
        with open('data/'+name+'.csv',newline='') as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len(set(r['prompt'] for r in rows))==n
        train.update(r['prompt'].split('Customer: ')[1] for r in rows)
    for split in ['pack','transfer','field']:
        test=load_rows('data/'+split+'.jsonl')
        shared=train.intersection(r['prompt'].split('Customer: ')[1] for r in test)
        assert not shared,shared

def command_score(row,cmd):
    if cmd is None:return row['status']=='ask',True
    status,y,_=replay(row['cart'],[[cmd]])
    assert status=='ok'
    return (status,y)==(row['status'],row['final']),False

def summarize(rows):
    pair=defaultdict(list)
    for r in rows:pair[r['pair']].append(r['correct'])
    assert all(len(g)==2 for g in pair.values())
    stats=dict(rows=len(rows),correct=sum(r['correct'] for r in rows),
               actionable=sum(r['actionable'] for r in rows),
               served_correct=sum(r['actionable']*r['correct'] for r in rows),
               unnecessary_holds=sum(r['actionable']*r['held'] for r in rows),
               invalid=sum(r['invalid'] for r in rows),previews=sum(1-r['held'] for r in rows),
               wrong_previews=sum(not r['held'] and not r['correct'] for r in rows),
               must_ask_violations=sum(not r['actionable'] and not r['held'] for r in rows),
               pairs=len(pair),both_correct=sum(all(g) for g in pair.values()))
    assert stats['previews']==stats['served_correct']+stats['wrong_previews']
    return stats

def study(partial=False):
    validate()
    semantic={'base':predictions('base'),'few':predictions('few')}
    if not partial or Path("results/intent-programs.jsonl").exists():semantic['intent']=predictions('intent')
    for outputs in semantic.values():assert set(outputs)==set(inputs())
    report={}
    logs=[]
    for split in ['pack','transfer','field']:
        test=load_rows('data/'+split+'.jsonl')
        raw={'pack2':predictions('direct') if split=='field' else
              {r['prompt']:r['output'] for r in load_rows('results/new2-'+split+'.jsonl')}}
        if not partial:raw['arithmetic']=predictions('arithmetic-'+split)
        for preds in raw.values():assert set(preds)==set(r['prompt'] for r in test)
        for i,r in enumerate(test):
            text=r['prompt'].split('Customer: ')[1]
            args=(text,r['labels'],r['packs'],r['cart'])
            key=prompt(text,r['labels'])
            def log(model,out,cmd,why):
                if model in raw:
                    s=inspect_result(r,out)
                    correct,held,invalid=s['state'],s['ask'] or not s['valid'],not s['valid']
                else:
                    correct,held=command_score(r,cmd)
                    invalid=False
                logs.append(dict(split=split,line=i+1,pair=r['pair'],lang=r['lang'],kind=r['kind'],
                    model=model,output=out,preview=out if model in raw else json.dumps(cmd),
                    reason=why,actionable=int(r['status']=='ok'),correct=int(correct),held=int(held),invalid=int(invalid)))
            for m,preds in raw.items():log(m,preds[r['prompt']],None,'direct')
            log('grammar','',*propose(*args))
            lexical=classify(*args)
            log('lexical',lexical,*resolve(*args,lexical,False))
            log('lexical-hybrid',lexical,*resolve(*args,lexical))
            log('lexical-confirmed',lexical,*confirmed(*args,lexical))
            for name,outputs in semantic.items():
                if name=='intent':
                    log('intent-confirmed',outputs[key],*confirmed(*args,outputs[key]))
                    log('cascade',outputs[key],*cascade(*args,outputs[key]))
                for hybrid in [False,True]:
                    out=outputs[key]
                    log(name+('-hybrid' if hybrid else '-calculator'),out,*resolve(*args,out,hybrid))
        report[split]={}
        for m in dict.fromkeys(r['model'] for r in logs):
            subset=[r for r in logs if r['split']==split and r['model']==m]
            stats=summarize(subset)
            report[split][m]=dict(overall=stats,language={lang:summarize([r for r in subset if r['lang']==lang])
                for lang in ['en','hi','mr','mix']},routes=dict(Counter(r['reason'] for r in subset)))
            print(split,m,*[stats[k] for k in ['correct','served_correct','unnecessary_holds','wrong_previews','must_ask_violations','invalid']])
    assert report['pack']['pack2']['overall']['correct']==566
    assert report['transfer']['pack2']['overall']['unnecessary_holds']==220
    if partial:return
    Path('../assets/intent.json').write_text(json.dumps(report,indent=2)+'\n')
    with open('../assets/routes.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(logs[0]))
        w.writeheader()
        w.writerows(logs)
if __name__=='__main__':study('--partial' in sys.argv)
