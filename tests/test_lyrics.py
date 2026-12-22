import json
import sys
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
sys.path.insert(0,'packages/live-lyrics')
import lyrics


class TestLyrics(unittest.TestCase):
    def test_seek_pause_cache(self):
        data = [{'duration':101,'syncedLyrics':'[00:01.25][00:05]A\n[00:03]B'}]
        def event(s):
            return json.dumps(dict(fields=dict(title='T',artist='A',duration='1:40',elapsed='0:0'+str(s),playing=s>0)))
        with TemporaryDirectory() as d, patch('subprocess.check_output',return_value=json.dumps(data)) as get:
            for _ in range(2):
                out = list(lyrics.stream(map(event,[2,4,5,2,0]),Path(d)))
                self.assertEqual([o['text'] for o in out],['♪ T','A','B','A','A',''])
                self.assertTrue(out[-1]['hidden'])
                self.assertEqual(out[2]['menu'][2]['title'],'▶ B')
            get.assert_called_once()

    def test_offset(self):
        self.assertEqual(lyrics.parse('[offset:200]\n[01:00.50]hi'), [(60.3,'hi')])
