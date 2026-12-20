"""Prepare a local continuation of Adaption Portions 2B using only the new pairs."""
import csv,json,random,sys
from pathlib import Path
def prepare(dest):
    dest.mkdir(exist_ok=False,parents=True)
    with open('data/roles.csv',newline='') as f:rows=list(csv.DictReader(f))[3000:]
    pairs=list(zip(rows[::2],rows[1::2],strict=True))
    rng=random.Random(134140)
    rng.shuffle(pairs)
    for split,group in [('train',pairs[:3400]),('valid',pairs[3400:])]:
        examples=[r for pair in group for r in pair]
        rng.shuffle(examples)
        with (dest/(split+'.jsonl')).open('w') as out:
            for r in examples:
                print(json.dumps(dict(messages=[dict(role='user',content=r['prompt']),dict(role='assistant',content=r['completion'])])),file=out)
if __name__=='__main__':prepare(Path(sys.argv[1]))
