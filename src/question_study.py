"""Retrieval ablation on known holds. Never returns an edit."""
from pathlib import Path
from collections import Counter
import sys,hashlib,json
from turn_guard import resolve,variants,plain,ASK,LEAD,rank,canonical
from turns_study import design,restatements

class Retrieval:
    def __init__(self,folder):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        for name,expected in [('model.onnx','6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452'),
                              ('tokenizer.json','be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037')]:
            assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==expected
        self.tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
        self.tok.enable_padding()
        self.tok.enable_truncation(max_length=128)
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=2
        self.net=ort.InferenceSession(str(folder/'model.onnx'),opts,providers=['CPUExecutionProvider'])
        self.vectors={}

    def encode(self,items):
        import numpy as np
        missing=list(dict.fromkeys(x for x in items if x not in self.vectors))
        for i in range(0,len(missing),128):
            keys=missing[i:i+128]
            encoded=self.tok.encode_batch(keys)
            ids=np.array([r.ids for r in encoded],dtype=np.int64)
            mask=np.array([r.attention_mask for r in encoded],dtype=np.int64)
            features=self.net.run(None,dict(input_ids=ids,attention_mask=mask,token_type_ids=np.zeros_like(ids)))[0]
            v=(features*mask[:,:,None]).sum(axis=1)
            v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12)
            self.vectors.update(zip(keys,v))
        return np.stack([self.vectors[x] for x in items])

    def choices(self,t,m):
        q=ASK.sub('',LEAD.sub('',plain(t))).removesuffix(' please')
        items=[q]+list(m.values())
        v=self.encode(items)
        scores=v[1:]@v[0]
        semantic=[k for _,k in sorted(zip(-scores,m))]
        lexical=variants(t,m) or rank(t,m)
        fusion=Counter()
        for ranking in (lexical,semantic[:3]):
            for i,k in enumerate(ranking):fusion[k]+=1/(60+i+1)
        combined=[k for k,_ in fusion.most_common(3)]
        return dict(lexical=lexical[:3],semantic=semantic[:3],fusion=combined)

def score(model,rows):
    totals=Counter()
    for t,m,g in rows:
        if resolve(t,m):continue
        totals['held']+=1
        for name,keys in model.choices(t,m).items():
            totals[name+'_top1']+=g[0] in keys[:1]
            totals[name+'_top3']+=g[0] in keys[:3]
    return totals

if __name__=='__main__':
    folder=Path(sys.argv[1])
    model=Retrieval(folder/'semantic141')
    result=dict(development=score(model,((t,m,g) for tag,t,m,g,_ in design(folder) if tag=='dash')),
                restatements=score(model,restatements(folder,Counter())))
    print(result)
    Path('../assets/question-study.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
