#!/usr/bin/env python3
"""Make the funny reaction photos for one post (Higgsfield platform API, Grok Imagine).
  python3 genmeme.py <spec.json> <outdir>          # every key in spec["photos"]
  python3 genmeme.py <spec.json> <outdir> q2       # redo just one
Writes <outdir>/<key>.jpg (keys: hook, q1, q2, after). Key file: HF_KEY_FILE. Never print the key."""
import json, os, sys, time, urllib.request, concurrent.futures as cf

API = 'https://platform.higgsfield.ai'
STYLE = (" Looks like a screenshot from a random low-quality front-camera phone video that became a viral reaction meme: "
         "an ordinary adult (18-30), TIGHT close-up, face fills most of the frame, slightly blurry, compressed, grainy, flat indoor light "
         "or car-seat daylight, unflattering real camera angle, very exaggerated relatable expression. Must look like a real person, not a model, "
         "not polished, not cinematic. No text, no captions, no watermark, no logos.")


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


def one(k, prompt, out):
    r = req(f'{API}/xai/grok-imagine-image-2.0', {'prompt': prompt + STYLE, 'aspect_ratio': '3:4'})
    if 'status_url' not in r:
        if 'credit' in str(r).lower():
            sys.exit('HIGGSFIELD_OUT_OF_CREDITS: top up the API balance (separate from the website plan)')
        raise SystemExit(f'submit failed for {k}: {r}')
    for _ in range(60):
        time.sleep(5)
        s = req(r['status_url'])
        st = s.get('status')
        if st == 'completed':
            urllib.request.urlretrieve(s['images'][0]['url'], f'{out}/{k}.jpg')
            return k
        if st == 'failed' and 'credit' in str(s.get('error','')).lower():
            sys.exit('HIGGSFIELD_OUT_OF_CREDITS: the API key balance is empty (top up on cloud.higgsfield.ai, or use the Higgsfield connector generate_image_batch with model auto, use_case ugc, aspect 3:4 and save results as <key>.jpg)')
        if st in ('failed', 'nsfw', 'canceled'):
            raise SystemExit(f'{k} {st}')
    raise SystemExit(f'{k} timed out')


spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
only = set(sys.argv[3:])
jobs = [(k, p) for k, p in spec['photos'].items() if not only or k in only]
with cf.ThreadPoolExecutor(4) as ex:
    for k in ex.map(lambda j: one(j[0], j[1], out), jobs):
        print('ok', k)
