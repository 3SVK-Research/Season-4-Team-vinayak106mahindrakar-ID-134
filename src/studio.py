"""Local-only reversible preview lab. No persistence, payment or checkout."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,argparse
from worlds import plan
from proof import rollback
from permutation import audit
from witness import archived

def lookup(text,labels):
    try:return audit(text,labels,archived())
    except KeyError:return None

BRIDGE=None
PORTIONS=None
VARIANTS=None
def run(d):
    if not isinstance(d,dict):raise ValueError('Expected an object')
    if d.get('segmented') is True:
        from turn_guard import route
        labels=d.get('menu')
        if not isinstance(labels,list) or not 1<=len(labels)<=80 or any(
                not isinstance(v,str) or not 1<=len(v.strip())<=80 for v in labels):
            raise ValueError('Expected one to eighty menu labels')
        menu={str(i):v.strip() for i,v in enumerate(labels)}
        result=route(d['text'],menu,d.get('source'))
        if d.get('rotate') is True and d.get('source')=='single_order':
            from variant_ui import audit as rotate
            result['diagnostic']=rotate(d['text'],menu,VARIANTS)
        return result
    if d.get('portions') is True:
        from service_ui import request
        return request(d,PORTIONS)
    if d.get('bridge'):
        from bridge_ui import request
        return request(d,BRIDGE)
    if d.get('undo'):return {'restored':rollback(d['cart'],d['undo'])}
    args={k:d[k] for k in ['readings','labels','sizes','cart','answers']}
    result=plan(**args,model=lookup)
    result['audit']=[]
    for t in d['readings']:
        votes=lookup(t,d['labels'])
        result['audit'].append(votes)
    return result

# Read browser connections independently, but keep all model calls on one worker.
worker=ThreadPoolExecutor(max_workers=1)
class Handler(BaseHTTPRequestHandler):
    timeout=10
    def reply(self,status,b,mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.path!='/':return self.reply(404,b'{}')
        self.reply(200,Path('studio.html').read_bytes(),'text/html')
    def do_POST(self):
        if self.path!='/preview' or self.headers.get_content_type()!='application/json':
            return self.reply(400,b'{}')
        if self.headers.get('Origin') not in (None,'http://127.0.0.1:'+str(self.server.server_port)):
            return self.reply(403,b'{}')
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=16000:raise ValueError('Request too large')
            data=worker.submit(run,json.loads(self.rfile.read(size))).result()
        except (ValueError,TypeError,KeyError,AssertionError,IndexError,AttributeError,RecursionError):
            return self.reply(400,b'{"error":"Check the catalogue, request and basket."}')
        self.reply(200,json.dumps(data,ensure_ascii=False).encode())
    def log_message(self,*args):pass
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',type=int,default=8134)
    p.add_argument('--bridge',help='Optional merged local 4B model for new single-count examples')
    p.add_argument('--portions',help='Optional local joint item and quantity model')
    p.add_argument('--variants',help='Merged diagnostic model for the three-rotation menu audit')
    options=p.parse_args()
    VARIANTS=options.variants
    PORTIONS=options.portions
    BRIDGE=options.bridge
    server=ThreadingHTTPServer(('127.0.0.1',options.port),Handler)
    print('http://127.0.0.1:'+str(server.server_port),flush=True)
    server.serve_forever()
