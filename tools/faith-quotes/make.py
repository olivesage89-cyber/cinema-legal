#!/usr/bin/env python3
"""Render the faith-quotes slideshow (Infinite Quotes style).
  python3 make.py <spec.json> <photodir> <outdir>
spec = {"slides":[{"photo":"<prompt>","text":["line 1","line 2"],"y":560,"size":46}, ...],
        "app":{"bg":6,"screen":"map"|"meeting","text":["this is where i found mine","Bible Meet"]}}
"y" = top of the text block in px on the 1080x1920 slide (put it in empty sky/space, never over faces or busy leaves).
Writes slide1..N.jpg (+ the app slide last) and contact.jpg."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = next(p for p in ['/usr/share/fonts/opentype/inter/Inter-Medium.otf', os.path.join(HERE, 'Inter-Medium.otf')] if os.path.exists(p))
SCREENS = {'map': os.path.join(HERE, '../faith-slides/assets/screen_map.png'),
           'meeting': os.path.join(HERE, '../faith-slides/assets/screen_meeting.png')}
def ph_path(pd, i):
    for ext in ('jpg', 'png'):
        if os.path.exists(f'{pd}/p{i}.{ext}'): return f'{pd}/p{i}.{ext}'
    sys.exit(f'missing photo p{i}')
def base(p):
    im = Image.open(p).convert('RGB'); w, h = im.size
    m = int(w * 0.015); im = im.crop((m, m, w - m, h - m)); w, h = im.size
    s = max(W / w, H / h); im = im.resize((int(w * s) + 1, int(h * s) + 1), Image.LANCZOS)
    x = (im.width - W) // 2; y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))
def text(im, lines, y, size=46):
    f = ImageFont.truetype(FONT, size)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); yy = y
    for ln in lines:
        tw = d.textlength(ln, font=f); d.text(((W - tw) / 2, yy), ln, font=f, fill=(0, 0, 0, 150)); yy += int(size * 1.3)
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(im.convert('RGBA'), sh); d = ImageDraw.Draw(im); yy = y
    for ln in lines:
        tw = d.textlength(ln, font=f); d.text(((W - tw) / 2, yy), ln, font=f, fill=(255, 255, 255, 255)); yy += int(size * 1.3)
    return im.convert('RGB')
spec = json.load(open(sys.argv[1])); pd, out = sys.argv[2], sys.argv[3]; os.makedirs(out, exist_ok=True)
n = 0
for i, s in enumerate(spec['slides'], 1):
    n += 1; text(base(ph_path(pd, i)), s['text'], s.get('y', 560), s.get('size', 46)).save(f'{out}/slide{n}.jpg', quality=92)
a = spec.get('app')
if a:
    bg = base(ph_path(pd, a.get('bg', len(spec['slides'])))).filter(ImageFilter.GaussianBlur(18))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)
    ph = Image.open(SCREENS[a.get('screen', 'map')]).convert('RGBA'); pw = 620
    ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS)
    mk = Image.new('L', ph.size, 0); ImageDraw.Draw(mk).rounded_rectangle((3, 3, ph.width - 4, ph.height - 4), radius=88, fill=255)
    ph.putalpha(Image.composite(ph.getchannel('A'), Image.new('L', ph.size, 0), mk))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste(Image.new('RGBA', ph.size, (0, 0, 0, 170)), ((W - pw) // 2 + 10, 350), ph)
    sh = sh.filter(ImageFilter.GaussianBlur(25)); bg = Image.alpha_composite(bg.convert('RGBA'), sh); bg.paste(ph, ((W - pw) // 2, 330), ph)
    n += 1; text(bg.convert('RGB'), a.get('text', ["this is where i found mine", "Bible Meet"]), 170, 46).save(f'{out}/slide{n}.jpg', quality=92)
ims = [Image.open(f'{out}/slide{k}.jpg') for k in range(1, n + 1)]
sheet = Image.new('RGB', (270 * n, 480))
for k, im in enumerate(ims): sheet.paste(im.resize((270, 480)), (k * 270, 0))
sheet.save(f'{out}/contact.jpg'); print('slides', n)
