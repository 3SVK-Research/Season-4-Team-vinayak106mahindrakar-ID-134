"""Optional paid replication with adaption==0.21.0. Never needed for scoring."""
from pathlib import Path
import argparse,csv,json,hashlib,os
from evaluate import load_rows,inspect_result

def verify():
    rows=load_rows('data/packtrain.jsonl')
    with open('data/packtrain.csv',newline='') as f:
        actual=list(csv.DictReader(f))
    assert len(rows)==len(actual)==8000
    for x,y in zip(rows,actual,strict=True):
        assert y=={k:x[k] for k in ['prompt','completion']}
        assert inspect_result(x,x['completion'])['state']
    assert not set(x['prompt'] for x in rows).intersection(r['prompt'] for r in load_rows('data/pack.jsonl'))
    print('Verified 8,000 distinct training inputs and held-out prompt separation.')
    assert len(set(x['prompt'] for x in rows))==8000

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['verify','upload','train','status','download'])
    p.add_argument('--state',type=Path,default=Path('checkpoints/pack2'))
    p.add_argument('--model',choices=['2B','4B'],default='2B')
    a=p.parse_args()
    verify()
    if a.action=='verify':return
    from adaption import Adaption
    client=Adaption()
    a.state.mkdir(exist_ok=True,parents=True)
    data=a.state/'dataset'
    run=a.state/'experiment'
    if a.action=='upload':
        if data.exists():raise SystemExit('Dataset already exists.')
        r=client.datasets.upload_file(Path('data/packtrain.csv'),name='CartEdit Team 134 measured packs',
            processing_mode='raw',column_mapping={'prompt':'prompt','completion':'completion'})
        data.write_text(r.dataset_id)
    elif a.action=='train':
        if run.exists():raise SystemExit('Experiment already exists.')
        d=client.datasets.get_status(data.read_text().strip())
        assert d.status=='succeeded' and d.row_count==8000
        opts={'voucher':os.environ['ADAPTION_VOUCHER']} if os.getenv('ADAPTION_VOUCHER') else {}
        r=client.autoscientist.create(dataset_id=d.dataset_id,training_method='instruction',
            model='Qwen/Qwen3.5-'+a.model,max_iterations=2,target_win_rate=0.90,
            idempotency_key=f'packs-{a.model}-{d.dataset_id}',hyperparams=dict(
                training_type='lora',lora_r=16,lora_alpha=32,n_epochs=2,learning_rate=0.00005,
                train_on_inputs=False,lr_scheduler_type='cosine',warmup_ratio=0.03,max_grad_norm=1.0),**opts)
        run.write_text(r.id)
    else:
        r=client.autoscientist.get(run.read_text().strip())
        print(r.status,r.iterations_completed,r.best_win_rate)
        if a.action=='download':
            assert r.status=='succeeded' and r.download_available
            with client.autoscientist.with_streaming_response.download(r.id,timeout=480) as response:
                response.stream_to_file(a.state/'best-checkpoint.tgz')
if __name__=='__main__':main()
