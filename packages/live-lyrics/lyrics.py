"""Read the same MediaRemote stream as StableBar 0.23."""
import bisect
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlencode


def parse(lrc):
    stamps = re.compile(r'\[(\d+):(\d{2}(?:\.\d+)?)\]')
    offset = re.search(r'\[offset:([+-]?\d+)\]', lrc, re.I)
    shift = int(offset[1])/1000 if offset else 0
    return sorted((60*int(m)+float(s)-shift, stamps.sub('', line).strip())
                  for line in lrc.splitlines() for m, s in stamps.findall(line))


def seconds(clock):
    n = 0
    for part in clock.split(':'):
        n = n*60 + int(part)
    return n


def lookup(key, folder):
    title, artist, duration = key
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / hashlib.sha256(repr(key).encode()).hexdigest()
    if path.exists() and time.time()-path.stat().st_mtime < (2592000 if path.stat().st_size else 3600):
        return parse(path.read_text())
    query = urlencode(dict(track_name=title, artist_name=artist))
    result = subprocess.check_output(['/usr/bin/curl','-sS','-A','StableBar Live Lyrics/1.0',
        '--max-time','7','--max-filesize','2000000','https://lrclib.net/api/search?'+query])
    hits = json.loads(result)
    if not isinstance(hits, list):
        raise ValueError()
    matches = [h for h in hits if h.get('syncedLyrics') and abs(float(h['duration'])-duration)<=4]
    best = min(matches, key=lambda h: abs(float(h['duration'])-duration), default={})
    raw = best.get('syncedLyrics','')
    path.write_text(raw)
    for old in sorted(folder.iterdir(), key=lambda p:p.stat().st_mtime)[:-150]:
        if re.fullmatch('[a-f0-9]{64}', old.name):
            old.unlink()
    return parse(raw)


def render(title, rows, elapsed):
    i = bisect.bisect_right([r[0] for r in rows], elapsed)-1
    text = rows[i][1] if i >= 0 else ''
    menu = [{'title': title[:150]}]
    for j in range(max(0,i-4), min(len(rows),i+7)):
        menu.append({'title': ('▶ ' if i == j else '') + (rows[j][1][:240] or '♪')})
    return {'text': (text or '♪ '+title)[:120], 'menu':menu}


def stream(events, folder):
    last, retry, rows = None, 0, []
    for event in events:
        f = json.loads(event)['fields']
        if not f.get('playing') or not f.get('title'):
            yield dict(text='', hidden=True)
            continue
        if not all(f.get(k) for k in ('artist','elapsed','duration')):
            yield dict(text='♪ '+f['title'], tooltip='Missing artist or timing')
            continue
        key = f['title'], f['artist'], seconds(f['duration'])
        if last != key or time.monotonic() >= retry:
            last = key
            yield dict(text='♪ '+key[0])
            try:
                rows = lookup(key, folder)
                retry = time.monotonic() + (3600 if not rows else 86400)
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
                rows, retry = [], time.monotonic()+120
        yield render(key[0],rows,seconds(f['elapsed'])) if rows else dict(text='No synced lyrics',tooltip=key[0])


if __name__ == '__main__':
    os.umask(0o077)
    app = Path(os.environ['STABLEBAR']).resolve().parents[1]
    proc = subprocess.Popen(['/usr/bin/perl',app/'Resources/now-playing.pl',
        app/'Frameworks/libStableBarNowPlaying.dylib','watch'],stdout=subprocess.PIPE)
    try:
        previous = None
        for output in stream(proc.stdout, Path(os.environ['STABLEBAR_STATE_DIR'])/'live-lyrics'):
            if output != previous:
                print(json.dumps(output),flush=True)
                previous = output
    finally:
        proc.terminate()
