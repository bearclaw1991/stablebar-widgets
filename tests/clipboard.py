"""Run JXA against an isolated pasteboard. Never access the general clipboard."""
import json
import os
from pathlib import Path
import select
import subprocess
from tempfile import TemporaryDirectory

with TemporaryDirectory() as folder:
    script = Path(folder)/'test.js'
    source = Path('packages/clipboard-history/history.js').read_text()
    assert source.count('$.NSPasteboard.generalPasteboard')==1
    script.write_text(source.replace('$.NSPasteboard.generalPasteboard','$.NSPasteboard.pasteboardWithUniqueName')
        .replace('while (true) {','''let count = 0
        while (true) {
            if (++count === 2) {
                pb.clearContents
                pb.setStringForType('fixture text',$.NSPasteboardTypeString)
            }
            if (count === 3) {
                pb.clearContents
                pb.setStringForType('password=123456',$.NSPasteboardTypeString)
            }
            if (count === 5 && ObjC.unwrap(pb.stringForType($.NSPasteboardTypeString)) !== 'fixture text')
                throw Error('restore failed')
            if (count === 5) dirty = true
        ''').replace("const app = ObjC.unwrap($.NSWorkspace.sharedWorkspace.frontmostApplication.bundleIdentifier) || ''","const app = 'test'"))
    cmd = ['osascript','-l','JavaScript',script]
    env = dict(os.environ,STABLEBAR_STATE_DIR=folder)
    p = subprocess.Popen(cmd,env=env,stdout=subprocess.PIPE)
    try:
        def read(label):
            assert select.select([p.stdout],[],[],6)[0]
            line = p.stdout.readline()
            assert b'fixture text' not in line and b'123456' not in line
            data = json.loads(line)
            assert data['text']==label
            return data
        read('Clips 0')
        item = read('Clips 1')['menu'][0]
        subprocess.run(cmd+[item['onClick'].split()[-1]],env=env,check=True)
        read('Clips 1')
        read('Clips 1')
        subprocess.run(cmd+['pause'],env=env,check=True)
        read('Clips paused')
        print('Private clipboard test passed')
    finally:
        p.terminate()
        p.wait()
