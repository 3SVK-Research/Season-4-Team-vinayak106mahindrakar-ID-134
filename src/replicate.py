"""Optional charged training replication. No secrets or downloaded files belong in git."""
from pathlib import Path
import argparse,os,csv
from intent_study import validate
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['arithmetic','intent','bridge','portions','portions2','roles','variants'])
    p.add_argument('action',choices=['verify','upload','train','status','download'])
    p.add_argument('--state',type=Path,required=True,help='Private directory outside repository')
    a=p.parse_args()
    if Path(__file__).resolve().parents[1] in (a.state.resolve(),*a.state.resolve().parents):
        raise ValueError('Choose a directory outside this checkout')
    validate()
    path=Path('data',('portions' if a.task=='portions2' else a.task)+'.csv')
    with path.open(newline='') as f:n=sum(1 for _ in csv.DictReader(f))
    if a.task in ('bridge','roles','variants') and n!=10000:raise ValueError('Invalid training row count')
    if a.task.startswith('portions') and n!=8000:raise ValueError('Invalid portions row count')
    if a.action=='verify':
        print(n,'training pairs checked')
        return
    from adaption import Adaption
    client=Adaption()
    state=a.state/a.task
    state.mkdir(exist_ok=True,parents=True)
    data=state/'dataset'
    run=state/'experiment'
    if a.action=='upload':
        if data.exists():raise SystemExit('Dataset already exists')
        r=client.datasets.upload_file(path,name='CartEdit Team 134 '+a.task,
            processing_mode='raw',column_mapping={'prompt':'prompt','completion':'completion'})
        data.write_text(r.dataset_id)
    elif a.action=='train':
        if run.exists():raise SystemExit('Experiment already exists')
        d=client.datasets.get_status(data.read_text().strip())
        if d.status!='succeeded' or d.row_count!=n:raise SystemExit('Check preprocessing status and row count')
        opts={'voucher':os.environ['ADAPTION_VOUCHER']} if os.getenv('ADAPTION_VOUCHER') else {}
        r=client.autoscientist.create(dataset_id=d.dataset_id,training_method='instruction',
            model=('Qwen/Qwen3.5-4B' if a.task in ('bridge','portions','variants') else 'Qwen/Qwen3.5-2B'),max_iterations=(1 if a.task in ('portions','portions2','roles','variants') else 2),target_win_rate=0.90,
            idempotency_key=f'cartedit-{a.task}-{d.dataset_id}',hyperparams=dict(
                training_type='lora',lora_r=16,lora_alpha=32,n_epochs=2,learning_rate=0.00005,
                train_on_inputs=False,lr_scheduler_type='cosine',warmup_ratio=0.03,max_grad_norm=1.0),**opts)
        run.write_text(r.id)
    else:
        r=client.autoscientist.get(run.read_text().strip())
        print(r.status,r.iterations_completed,r.best_win_rate)
        if a.action=='download':
            if r.status!='succeeded' or not r.download_available:raise SystemExit('No checkpoint ready')
            with client.autoscientist.with_streaming_response.download(r.id,timeout=480) as response:
                response.stream_to_file(state/'best-checkpoint.tgz')
if __name__=='__main__':main()
