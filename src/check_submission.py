"""Verify the private submission from a clean checkout. Standard library only."""
import csv,hashlib,json,re,subprocess,sys,tempfile,shutil
from pathlib import Path
from xml.etree import ElementTree
root=Path(__file__).resolve().parents[1]
if not __debug__:raise RuntimeError('Run with Python assertions enabled')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def checks(base,manifest):
    for line in manifest.read_text().splitlines():
        expected,name=line.split(None,1)
        assert digest(base/name)==expected,name
def files(base):
    return {str(p.relative_to(base)):digest(p) for p in base.rglob('*') if p.is_file() and p.suffix not in ['.pyc'] and '.git' not in p.parts and '__pycache__' not in p.parts and 'checkpoints' not in p.parts}
src=root/'src'
assets=root/'assets'
for name in ['benchmark','sample','transfer','field','programs','extension']:
    checks(src,assets/(name+'.sha256'))
checks(src,assets/'bridge-evidence.sha256')
checks(src,assets/'order-evidence.sha256')
checks(src,assets/'roles-evidence.sha256')
checks(src,assets/'turn-evidence.sha256')
checks(src,assets/'variant-evidence.sha256')
for name in ['portions','portions2','roles','variants']:
    checks(assets/name,assets/name/'SHA256SUMS')
checks(assets/'bridge',assets/'bridge/SHA256SUMS')
checks(assets/'pack2',assets/'pack2/SHA256SUMS')
meta=json.loads((assets/'autoscientist-pack2.json').read_text())
assert meta['adapter_sha256']==digest(assets/'pack2/adapter_model.safetensors')
assert meta['training_csv_sha256']==digest(src/'data/packtrain.csv')
for model in ['intent','arithmetic']:
    checks(assets/model,assets/model/'SHA256SUMS')
    run=json.loads((assets/('autoscientist-'+model+'.json')).read_text())
    assert run['status']=='succeeded'
    assert run['adapter_sha256']==digest(assets/model/'adapter_model.safetensors')
    assert run['training_csv_sha256']==digest(src/'data'/(model+'.csv'))
for p in [root/'README.md',root/'paper.md',assets/'models.md',assets/'intent-method.md',assets/'decision-lab.md',assets/'bridge-results.md',assets/'order-study.md',assets/'count-roles.md',assets/'turns.md',assets/'variant-plan.md']:
    for href in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if not href.startswith('https://'):assert (p.parent/href.split('#')[0]).exists(),href
ElementTree.parse(assets/'actionable.svg')
ElementTree.parse(assets/'decision.svg')
with tempfile.TemporaryDirectory() as folder:
    dest=Path(folder)/'study'
    shutil.copytree(root,dest,ignore=shutil.ignore_patterns('.git','checkpoints','__pycache__','.venv','.env*'))
    before=files(dest)
    for entry in ['season_data.py','challenge134.py','followup.py prepare','transfer134.py make','train_packs.py verify',
                  'test_pack.py','verify.py','study.py','sensitivity.py','boundary.py','regress.py','followup.py sample134 new2',
                  'followup.py pack new2','transfer134.py score','figures.py','explorer134.py',
                  'intent_data.py','arithmetic_data.py','field_data.py','test_resolver.py',
                  'speech_probe.py','cascade_test.py','intent_study.py','route_view.py',
                  'target_test.py','stress_proof.py','test_worlds.py','vote_study.py','witness_test.py',
                  'planner_study.py','unseen.py','verify_extension.py',
                  'train_bridge.py','unpack_bridge.py','test_bridge.py','verify_bridge.py','bridge_external.py',
                  'train_portions.py','test_service.py','portions_score.py','alignment_score.py','service_score.py',
                  'unpack_portions.py','portion_models.py','final_models.py','compare_portions.py','train_roles.py','role_retail.py','test_roles.py','test_turn_guard.py','train_variants.py','variant_report.py','test_variant_ui.py','test_connections.py','package_demo.py']:
        r=subprocess.run([sys.executable,'-B',*entry.split()],cwd=dest/'src',capture_output=True,text=True)
        if r.returncode:raise RuntimeError(entry+'\n'+r.stdout[-500:]+'\n'+r.stderr[-900:])
        print('OK',entry, len(r.stdout.splitlines()) if entry=='verify.py' else '')
    after=files(dest)
    assert before==after,[p for p in set(before)|set(after) if before.get(p)!=after.get(p)]
print('All data, scoring outputs, local links, model checksums and figures verified.')
