"""Exercise upgrades without modifying the running bar or its package inventory."""
from pathlib import Path
import json
import shutil
import subprocess
from tempfile import TemporaryDirectory

sb = '/Applications/StableBar.app/Contents/MacOS/StableBar'
with TemporaryDirectory() as folder:
    base = Path(folder)
    config = base/'config.json'
    def cli(*args):
        subprocess.run([sb,'--config',config,*args],check=True,stdout=subprocess.DEVNULL)
    selected = []
    config.write_text('{}')
    for p in sorted(Path('packages').iterdir()):
        cli('--inspect-package',p.resolve())
        old = shutil.copytree(p,base/p.name)
        manifest = old/'package.json'
        data = json.loads(manifest.read_text())
        version = data['version']
        data['version'] = '0.0.1'
        manifest.write_text(json.dumps(data))
        cli('--install-package',old)
        selected.append(dict(id=p.name,version='0.0.1',enabled=True))
    for new in [False,True]:
        if new:
            for item in selected:
                src = Path('packages',item['id'])
                cli('--install-package',src.resolve())
                item['version'] = json.loads((src/'package.json').read_text())['version']
                assert (base/'packages'/src.name/item['version']/'package.json').exists()
        config.write_text(json.dumps(dict(packages=selected)))
        cli('--validate',config)
        print('Validated',len(selected),'updated' if new else 'initial','packages together')
