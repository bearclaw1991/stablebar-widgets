import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import json
import os
import subprocess
from api import query, run


def status():
    if os.environ.get('MODE')=='Local':
        raw = subprocess.check_output(['docker','ps','-a','--format','{{json .}}'],
            text=True,stderr=subprocess.DEVNULL,timeout=7,env={'HOME':os.environ['HOME'],
            'PATH':'/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin'})
        items = [(d['Names'],d['State']) for d in map(json.loads,raw.splitlines())]
    else:
        containers = query('docker { containers { names state } }')['docker']['containers']
        items = [(d['names'][0].lstrip('/'),d['state']) for d in containers]
    running = sum(s.lower()=='running' for _,s in items)
    items.sort(key=lambda x:(x[1].lower()=='running',x[0]))
    return dict(text=f'Docker {running}/{len(items)}',menu=[dict(title=n,detail=s) for n,s in items[:100]]
                or [dict(title='No containers')])


if __name__=='__main__':
    run('Docker',status)
