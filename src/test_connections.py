"""A speculative browser connection must not prevent a second tab from loading."""
import json,socket,threading
from http.client import HTTPConnection
from studio import Handler,ThreadingHTTPServer

with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with socket.create_connection(server.server_address,timeout=3) as idle:
            idle.sendall(b'GET / HTTP/1.1\r\n')
            client=HTTPConnection(*server.server_address,timeout=3)
            client.request('GET','/')
            response=client.getresponse()
            assert response.status==200 and b'segQty' in response.read()
            body=json.dumps(dict(segmented=True,source='single_order',text='2 iced lattes',
                                 menu=['Latte (Hot)','Latte (Iced)']))
            client.request('POST','/preview',body,{'Content-Type':'application/json'})
            response=client.getresponse()
            data=json.loads(response.read())
            assert response.status==200 and (data['base'],data['count'])==('Latte (Iced)',2)
            client.close()
    finally:
        server.shutdown()
        thread.join()
print('Verified page and order preview while another connection is idle.')
