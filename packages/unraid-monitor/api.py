"""HTTPS only. Do not forward credentials across redirects or log errors."""
import http.client
import json
import os
import ssl
from urllib.parse import urlsplit


def request(path, body=None, ha=False):
    url = urlsplit(os.environ.get('SERVER','').strip())
    token = os.environ.get('TOKEN')
    if url.scheme!='https' or not url.hostname or url.username or url.query or url.fragment or not token:
        raise ValueError('Setup required')
    headers = {'Content-Type':'application/json'}
    if ha:
        headers['Authorization']='Bearer '+token
    else:
        headers['x-api-key']=token
    conn = http.client.HTTPSConnection(url.hostname,url.port,timeout=7,context=ssl.create_default_context())
    try:
        conn.request('GET' if body is None else 'POST',url.path.rstrip('/')+path,
                     None if body is None else json.dumps(body),headers)
        r = conn.getresponse()
        if not 200 <= r.status < 300:
            raise ValueError()
        return json.loads(r.read(8388608))
    finally:
        conn.close()


def query(fields):
    result = request('/graphql',dict(query='{ '+fields+' }'))
    if result.get('errors'):
        raise ValueError()
    return result['data']


def run(name, fn):
    try:
        print(json.dumps(fn()))
    except Exception:
        print(json.dumps(dict(text=name+' unavailable',tooltip='Check HTTPS URL, credentials, permissions and settings.')))
