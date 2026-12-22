import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from api import query, run


def status():
    array = query('array { state disks { name status numErrors } }')['array']
    disks = [d for d in array['disks'] if d]
    errors = sum(int(d['numErrors'] or 0) for d in disks)
    label = 'Unraid '+array['state'] + (' ⚠ '+str(errors) if errors else '')
    return dict(text=label,menu=[dict(title=d['name'] or 'Disk',detail='%s · %s errors' %
                (d['status'],d['numErrors'] or 0)) for d in disks] or [dict(title=array['state'])])


if __name__=='__main__':
    run('Unraid',status)
