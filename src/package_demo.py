"""Build a compact copy of the read-only demo from the checked-out submission."""
import ast
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

src=Path(__file__).resolve().parent
target=src.parent/'assets'/'CartEdit-Demo.zip'
folder='CartEdit-Demo/'
guide="""CartEdit | Team 134 | 3SVK Season 4

Extract the entire ZIP. Open a terminal inside CartEdit-Demo.
Start the included server with Python 3.10 or later.

  macOS and Linux    python3 studio.py
  Windows            py -3 -X utf8 studio.py

Open http://127.0.0.1:8134/ in a browser on the same computer.
If the port is busy, use studio.py --port 8135 and open the printed address.
Press Ctrl+C in the terminal to stop the server.

Choose Missing temperature. Select Latte (Iced), type 2, then press Enter.
Choose Two matching products to see why a menu collision requires a hold.
Try Two readings for the reversible basket experiment.

This is a local simulation. Nothing is ordered. The full-menu matcher and
basket controls run locally. Saved responses support the archived examples.
Optional live neural audits need separate model weights from the assigned
repository. See assets/models.md there for setup. No API key is required.
"""
def files():
    pending=['studio']
    modules=set()
    while pending:
        name=pending.pop()
        path=src/(name+'.py')
        if name in modules or not path.is_file():continue
        modules.add(name)
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node,ast.ImportFrom) and node.module:pending.append(node.module)
            if isinstance(node,ast.Import):pending.extend(x.name for x in node.names)
    paths=[name+'.py' for name in sorted(modules)]+['studio.html','data/intent.csv','results/intent-programs.jsonl',
            'results/permutations.jsonl','results/bridge4-audit.jsonl']
    return {**{folder+p:(src/p).read_bytes() for p in paths},folder+'LICENSE':(src.parent/'LICENSE').read_bytes(),
            folder+'START-HERE.txt':guide.encode()}

if __name__=='__main__':
    entries=files()
    if sys.argv[1:]==['--build']:
        with ZipFile(target,'w') as z:
            for k,v in entries.items():z.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED)
    with ZipFile(target) as z:
        assert sorted(z.namelist())==sorted(entries)
        for k,v in entries.items():assert z.read(k)==v,k
    print(len(entries),'demo files verified')
