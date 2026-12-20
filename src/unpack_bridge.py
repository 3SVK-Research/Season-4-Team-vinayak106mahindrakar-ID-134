"""Verify the eight raw byte segments and reconstruct the exact Adaption adapter."""
import hashlib,json,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/bridge'
def check(dest=None):
    expected=json.loads((SOURCE.parent/'autoscientist-bridge.json').read_text())
    assert expected['status']=='succeeded' and expected['model']=='Qwen/Qwen3.5-4B'
    assert hashlib.sha256((ROOT/'src/data/bridge.csv').read_bytes()).hexdigest()==expected['training_csv_sha256']
    parts=sorted(SOURCE.glob('weights.part*'))
    if len(parts)!=8:raise ValueError('Missing adapter segments')
    checksum=hashlib.sha256()
    for p in parts:
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1048576),b''):checksum.update(block)
    if checksum.hexdigest()!=expected['adapter_sha256']:raise ValueError('Checkpoint mismatch')
    if dest:
        dest.mkdir(parents=True,exist_ok=False)
        for name in ['adapter_config.json','LICENSE','NOTICE']:shutil.copyfile(SOURCE/name,dest/name)
        with (dest/'adapter_model.safetensors').open('xb') as out:
            for part in parts:
                with part.open('rb') as f:shutil.copyfileobj(f,out)
    print('Verified original 4B adapter',checksum.hexdigest())
if __name__=='__main__':check(Path(sys.argv[1]) if len(sys.argv)>1 else None)
