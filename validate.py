"""Validate source, index, and archived bytes against the official schemas."""
import hashlib
import json
from pathlib import Path
import sys
import tarfile
from jsonschema import Draft7Validator

schemas = Path(sys.argv[1])
packages = Path('packages')
dist = Path('dist')
entries = json.loads((dist/'index.json').read_text())['packages']
assert len(entries) == len(set(p['id'] for p in entries)) == len(list(packages.iterdir()))
for entry in entries:
    root = packages / entry['id']
    assert root.parent == packages and root.name not in ('.','..')
    manifest = json.loads((root/'package.json').read_text())
    for key in ('id','version','name'):
        assert entry[key] == manifest[key]
    for filename,schema in [('package.json','package'),(manifest['entry'],'stablebar')]:
        Draft7Validator(json.loads((schemas/(schema+'.schema.json')).read_text())).validate(
            json.loads((root/filename).read_text()))
    assert entry['archive'] == entry['id']+'-'+entry['version']+'.tar.gz'
    archive = dist/entry['archive']
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == entry['sha256']
    expected = {str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.isdir():
                continue
            assert member.isfile()
            assert tar.extractfile(member).read() == expected.pop(str(Path(member.name)))
    assert not expected
    print('Validated',root.name)
