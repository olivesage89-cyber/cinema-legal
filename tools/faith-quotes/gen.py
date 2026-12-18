#!/usr/bin/env python3
"""Generate the cinematic film-photo backgrounds (Higgsfield platform API, Grok Imagine text-to-image).
  python3 gen.py <spec.json> <outdir>            # all slides with "photo"
  python3 gen.py <spec.json> <outdir> 3 5        # only redo slides 3 and 5
Writes <outdir>/p<N>.jpg. Key: HF_KEY_FILE (file with `HF_KEY=id:secret` or `id:secret`). Never print the key."""
import json, os, sys, time, urllib.request, concurrent.futures as cf

API = 'https://platform.higgsfield.ai'
STYLE = (" Candid 35mm film photograph, realistic and unposed, people small in the frame with faces turned away or too far to see, "
         "soft natural light, gentle film grain, muted natural colors, lots of empty sky or calm space in the upper third, "
         "no text, no logos, no watermark.")


def key():
    for line in open(os.environ['HF_KEY_FILE']):
        line = line.strip()
        if line.startswith('HF_KEY='):
            return line.split('=', 1)[1].strip()
        if ':' in line and not line.startswith('#'):
            return line
    sys.exit('no key in HF_KEY_FILE')


def req(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': 'Key ' + key(), 'Content-Type': 'application/json'},
                               method='POST' if body is not None else 'GET')
    try:
        with urllib.request.urlopen(r, timeout=90) as f:
            return json.loads(f.read())
    except urllib.error.HTTPError as e:
        return {'http_error': e.code, 'detail': (e.read() or b'')[:300].decode('utf8', 'ignore')}


def one(i, prompt, out):
    r = req(f'{API}/xai/grok-imagine-image-2.0', {'prompt': prompt + STYLE, 'aspect_ratio': '9:16'})
    if 'status_url' not in r:
        if 'credit' in str(r).lower():
            sys.exit('HIGGSFIELD_OUT_OF_CREDITS: top up the API balance (separate from the website plan)')
        raise SystemExit(f'submit failed for p{i}: {r}')
    for _ in range(60):
        time.sleep(5)
        s = req(r['status_url'])
        st = s.get('status')
        if st == 'completed':
            url = s['images'][0]['url']
            urllib.request.urlretrieve(url, f'{out}/p{i}.jpg')
            return i
        if st == 'failed' and 'credit' in str(s.get('error', '')).lower():
            sys.exit('HIGGSFIELD_OUT_OF_CREDITS: API key balance empty; use the Higgsfield connector fallback (see README)')
        if st in ('failed', 'nsfw', 'canceled'):
            raise SystemExit(f'p{i} {st}')
    raise SystemExit(f'p{i} timed out')


spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
only = {int(x) for x in sys.argv[3:]}
jobs = [(i, s['photo']) for i, s in enumerate(spec['slides'], 1) if s.get('photo') and (not only or i in only)]
with cf.ThreadPoolExecutor(4) as ex:
    for i in ex.map(lambda j: one(j[0], j[1], out), jobs):
        print('ok p%d' % i)
