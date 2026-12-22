from unittest import TestCase
from unittest.mock import patch,Mock
import os
import runpy
import sys


class Services(TestCase):
    def load(self,name):
        return runpy.run_path('packages/'+name+'/status.py')['status']

    def test_array(self):
        fn = self.load('unraid-monitor')
        with patch.dict(fn.__globals__, query=lambda _:dict(array=dict(state='STARTED',
            disks=[dict(name='Disk',status='OK',numErrors='2')]))):
            self.assertIn('⚠ 2',fn()['text'])

    def test_docker(self):
        fn = self.load('docker-monitor')
        with patch.dict(fn.__globals__,query=lambda _:dict(docker=dict(containers=[
            dict(names=['/a'],state='RUNNING'),dict(names=['/b'],state='EXITED')]))):
            self.assertEqual(fn()['text'],'Docker 1/2')

    def test_ha(self):
        fn = self.load('home-assistant')
        http = Mock(return_value=[dict(entity_id='light.test',state='on')])
        with patch.dict(fn.__globals__,request=http),patch.dict(os.environ,ENTITIES='light.test'):
            with patch.object(sys,'argv',['status.py']):
                self.assertIn('onClick',fn()['menu'][0])
            with patch.object(sys,'argv',['status.py','light.test']):
                fn()
                http.assert_called_with('/api/services/light/toggle',{'entity_id':'light.test'},ha=True)
            with patch.object(sys,'argv',['status.py','light.other']):
                fn()
                self.assertEqual(http.call_count,2)

    def test_peers(self):
        fn = self.load('tailscale-peers')
        self.assertEqual(len(fn(dict(BackendState='Running',Peer={'a':dict(Online=False)}))['menu']),1)
