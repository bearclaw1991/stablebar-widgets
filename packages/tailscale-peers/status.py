import json
import shutil
import subprocess

def status(data):
    state = data.get('BackendState','Offline')
    ip = (data.get('TailscaleIPs') or ['—'])[0]
    peers = sorted((p for p in (data.get('Peer') or {}).values() if p.get('Online')),
                   key=lambda p:p.get('HostName',''))
    menu = [dict(title=state,detail=ip)]
    if state=='Running':
        menu += [dict(title=p.get('HostName') or 'Peer',detail=(p.get('TailscaleIPs') or ['—'])[0]) for p in peers[:80]]
    return dict(text='TS '+(ip if state=='Running' else state),menu=menu)

if __name__=='__main__':
    try:
        cli = shutil.which('tailscale') or '/Applications/Tailscale.app/Contents/MacOS/Tailscale'
        print(json.dumps(status(json.loads(subprocess.check_output([cli,'status','--json'],timeout=6,stderr=subprocess.DEVNULL)))))
    except (ValueError,OSError,subprocess.SubprocessError):
        print('{"text":"Tailscale unavailable"}')
