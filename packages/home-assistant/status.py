import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import os
import re
import sys
from api import request, run


def status():
    ids = [i.strip() for i in os.environ.get('ENTITIES','').split(',') if i.strip()][:20]
    if not ids or not all(re.fullmatch('[a-z0-9_]+[.][a-z0-9_]+',i) for i in ids):
        return dict(text='Set HA entities')
    allowed = ('light','switch','fan')
    if len(sys.argv)>1:
        target = sys.argv[1]
        domain = target.split('.')[0]
        if target in ids and domain in allowed:
            request('/api/services/'+domain+'/toggle',dict(entity_id=target),ha=True)
        return dict(text='HA')
    states = {s['entity_id']:s for s in request('/api/states',ha=True) if s['entity_id'] in ids}
    menu = []
    for entity in ids:
        s = states.get(entity,{})
        attrs = s.get('attributes',{})
        row = dict(title=attrs.get('friendly_name',entity)[:90],
                   detail=(s.get('state','missing')+' '+str(attrs.get('unit_of_measurement',''))).strip()[:80])
        if entity.split('.')[0] in allowed and s.get('state') in ('on','off'):
            row['title'] = 'Toggle · '+row['title']
            row['onClick'] = '/usr/bin/python3 -I -B "$PACKAGE_DIR/status.py" '+entity
        menu.append(row)
    return dict(text='HA '+menu[0]['detail'][:22],menu=menu)


if __name__=='__main__':
    run('HA',status)
