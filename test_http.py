import tempfile, threading, unittest, json, http.client
from pathlib import Path
from unittest.mock import patch
import app

class LocalAPI(unittest.TestCase):
    def test_local_contract(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(app,'ROOT',Path(temp)), app.HTTPServer(('127.0.0.1',0),app.Handler) as server:
            Path(temp,'setup.sql').write_bytes(Path(__file__).with_name('setup.sql').read_bytes())
            origin='http://127.0.0.1:'+str(server.server_port)
            threading.Thread(target=server.serve_forever,daemon=True).start()
            def request(method='GET',body=None,**headers):
                c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=4)
                c.request(method,'/api?date=2026-12-22',body,headers)
                r=c.getresponse()
                r.read()
                c.close()
                return r.status
            try:
                with patch.object(app,'url',origin,create=True):
                    self.assertEqual(request(),200)
                    self.assertEqual(request(Host='unrelated.example'),403)
                    self.assertEqual(request('POST','{}'),403)
                    headers={'Origin':origin,'Content-Type':'application/json'}
                    self.assertEqual(request('POST',' '*2050,**headers),413)
                    self.assertEqual(request('POST','{}',**headers),409)
            finally:server.shutdown()
if __name__=='__main__':unittest.main()
