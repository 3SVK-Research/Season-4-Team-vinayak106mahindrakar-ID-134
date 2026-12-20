"""Validate vendor export bytes, training inputs and checkpoint layout."""
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def restore(name,dest=None):
    base={'portions':'4B','portions2':'2B','roles':'2B','variants':'4B'}[name]
    src=ROOT/'assets'/name
    meta=json.loads((src.parent/('autoscientist-'+name+'.json')).read_text())
    assert meta['status']=='succeeded' and meta['model']=='Qwen/Qwen3.5-'+base
    dataset='portions' if name.startswith('portions') else name
    assert meta['training_csv_sha256']==hashlib.sha256((ROOT/'src/data'/(dataset+'.csv')).read_bytes()).hexdigest()
    assert meta['training_rows']==(8000 if dataset=='portions' else 10000)
    parts=sorted(src.glob('weights.part??'))
    checksum=hashlib.sha256()
    for p in parts:checksum.update(p.read_bytes())
    if not parts or checksum.hexdigest()!=meta['adapter_sha256']:raise ValueError('Adapter checksum mismatch')
    if dest:
        dest.mkdir(parents=True,exist_ok=False)
        for f in ('adapter_config.json','LICENSE','NOTICE'):shutil.copyfile(src/f,dest/f)
        with (dest/'adapter_model.safetensors').open('xb') as out:
            for p in parts:
                with p.open('rb') as f:shutil.copyfileobj(f,out)
    print(name,checksum.hexdigest())

if __name__=='__main__':
    if len(sys.argv)==1:
        for name in ('portions','portions2','roles','variants'):restore(name)
    else:restore(sys.argv[1],Path(sys.argv[2]) if len(sys.argv)>2 else None)
