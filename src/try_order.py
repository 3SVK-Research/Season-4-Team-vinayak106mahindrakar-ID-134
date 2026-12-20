"""Inspect an arbitrary single-turn request with the guard and optional merged MLX model."""
import argparse,json
from season_data import HEADER
from guarded_preview import propose
from pack_policy import parse,combine
from replay import replay

def preview(text,labels,packs,cart,model_dir=None):
    def view(cmd):
        if cmd is None:return {'decision':'clarify','basket':cart}
        status,end,_=replay(cart,[[cmd]])
        assert status=='ok'
        return {'decision':'preview','edit':cmd,'basket':end}
    rule,reason=propose(text,labels,packs,cart)
    result={'request':text,'catalogue':labels,'pack_sizes':packs,'before':cart,
            'revised_guard':view(rule),'reason':reason}
    if model_dir:
        from mlx_lm import load,batch_generate
        basket=', '.join(f'{k}={labels[k]} ({cart[k]})' for k in 'ABC')
        spec=', '.join(f'{k}={packs[k]}' for k in 'ABC')
        prompt=f'{HEADER}\nCart: {basket}\nPacks: {spec}\nCustomer: {text}'
        model,tok=load(model_dir)
        tokens=tok.apply_chat_template([dict(role='user',content=prompt)],tokenize=True,
                                         enable_thinking=False,add_generation_prompt=True)
        raw=batch_generate(model,tok,[tokens],max_tokens=64,verbose=False).texts[0]
        cmd=parse(raw,cart)
        result.update(raw=raw,model_only=view(cmd),checked=view(combine(rule,cmd)))
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('request',nargs='?',default='Increase syrup by 900ml')
    a.add_argument('--labels',nargs=3,default=['nectar','syrup','apple nectar'])
    a.add_argument('--packs',nargs=3,default=['250ml','300ml','500ml'])
    a.add_argument('--counts',nargs=3,type=int,default=[7,8,6])
    a.add_argument('--model',help='Local merged MLX checkpoint directory')
    cfg=a.parse_args()
    if not all(0<=i<=999 for i in cfg.counts):a.error('Counts must be from 0 to 999.')
    if any(any(c in x for c in '\n\r,=()') for x in cfg.labels+cfg.packs) or any(c in cfg.request for c in '\n\r'):
        a.error('Use a single line and simple product labels.')
    print(json.dumps(preview(cfg.request,*(dict(zip('ABC',v)) for v in
        [cfg.labels,cfg.packs,cfg.counts]),cfg.model),indent=2,ensure_ascii=False))
