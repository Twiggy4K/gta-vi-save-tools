# Desktop integration guards. GPL v3 + NOTICE.
import sys
import json
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'engine'))
import workbench as w

class StackCapTests(unittest.TestCase):
    def test_upstream_cap_does_not_offer_more_than_100_extra_stacks(self):
        self.assertEqual(w.money.STACK_CAP,100)
        with patch.object(w.money,'_own_limit',return_value=100000),patch.object(w.money,'_new_stacks',return_value=9999):
            self.assertEqual(w.money._limit('bank',[{'box':w.money.STACK_BOX,'rows':[0]}],1),8600000)
            self.assertEqual(w.money._limit('bank',[{'box':w.money.STACK_BOX,'rows':list(range(3219))}],1),8600000)

class DesktopGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_port,cls.old_token=w.PORT,w.DESKTOP_TOKEN
        w.DESKTOP_TOKEN='fictional-desktop-test-token'
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),w.H)
        w.PORT=cls.server.server_address[1]
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();w.PORT,w.DESKTOP_TOKEN=cls.old_port,cls.old_token
    def request(self,path,token=None,post=False):
        h={} if token is None else {'X-Workbench-Desktop':token}
        return self.opener.open(urllib.request.Request('http://127.0.0.1:'+str(w.PORT)+path,data=b'{}' if post else None,headers=h),timeout=3)
    def test_readiness_requires_instance_secret(self):
        for token in [None,'wrong']:
            with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/desktop/ready',token)
            self.assertEqual(e.exception.code,403)
        with self.request('/api/desktop/ready',w.DESKTOP_TOKEN) as r:self.assertTrue(json.load(r)['ready'])
    def test_shutdown_without_secret_is_refused(self):
        with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/desktop/stop','wrong',True)
        self.assertEqual(e.exception.code,403)
    def test_shutdown_while_export_is_running_is_refused(self):
        old=w.app.JOB['status'];w.app.JOB['status']='running'
        try:
            with self.assertRaises(urllib.error.HTTPError) as e:self.request('/api/desktop/stop',w.DESKTOP_TOKEN,True)
            self.assertEqual(e.exception.code,409)
        finally:w.app.JOB['status']=old

if __name__=='__main__':unittest.main()
