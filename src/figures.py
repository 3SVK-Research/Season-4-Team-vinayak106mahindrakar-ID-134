"""Generate the paper's vector figure directly from the saved predictions."""
from pathlib import Path
import json
from html import escape
from evaluate import load_rows,inspect_result
palette=['#116653','#cb5434','#b7c4d0']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="490" viewBox="0 0 1050 490" role="img" aria-label="Actionable requests only, broken down by right, wrong and held model decisions"><rect width="1050" height="490" fill="#f5f6f2" rx="15"/>']
def text(x,y,label,size=16,bold=400,color='#163536'):
    svg.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{bold}" fill="{color}">{escape(str(label))}</text>')
text(32,45,'What happens when an edit is possible?',29,700)
text(32,75,'Actionable requests only. A hold includes an explicit question or invalid output.',17)
for i,name in enumerate(['Right','Wrong','Held']):
    x=724+100*i
    svg.append(f'<rect x="{x}" y="58" width="13" height="13" fill="{palette[i]}"/>')
    text(x+18,70,name,15,600)
for split,n,y in [('pack',528,115),('transfer',256,305)]:
    text(32,y,('01    Paired benchmark' if split=='pack' else '02    Transfer to new products')+f'    ·    {n} actionable requests',18,700)
    rows=load_rows(f'data/{split}.jsonl')
    for i,(k,label) in enumerate([('pack4','4B'),('pack3','2B V3'),('new2','Pack 2B')]):
        run=load_rows(f'results/{k}-{split}.jsonl')
        v=[inspect_result(r,p['output']) for r,p in zip(rows,run,strict=True) if r['status']=='ok']
        assert len(v)==n
        right=sum(m['state'] for m in v)
        hold=sum(not m['valid'] or m['ask'] for m in v)
        yy=y+22+i*45
        text(32,yy+20,label,17,600)
        x=157
        for j,count in enumerate([right,n-hold-right,hold]):
            w=count*525/n
            svg.append(f'<rect x="{x}" y="{yy}" width="{w}" height="25" fill="{palette[j]}"/>')
            x+=w
            text(742+j*100,yy+19,count,17,700)
svg.append('</svg>')
Path('../assets/actionable.svg').write_text('\n'.join(svg))
