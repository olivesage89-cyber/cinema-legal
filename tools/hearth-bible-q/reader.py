"""Render Hearth's KJV reader screen for any chapter, using the real App Store
screenshot (3-reader.png) as the frame. Returns the image and the box of the
highlighted verse(s).

  from reader import render
  img, box = render("Acts", 20, start=7, highlight=[9])
"""
import json
from PIL import Image, ImageDraw, ImageFont

import os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets') + '/'
KJV = A + 'kjv.json'
SHARED = A
PIX = ImageFont.truetype(SHARED + 'PixelifySans.ttf', 42, layout_engine=ImageFont.Layout.BASIC)  # BASIC: no 'fi' ligature (font lacks it)
SILK = ImageFont.truetype(SHARED + 'Silkscreen-Regular.ttf', 34)
SILK_S = ImageFont.truetype(SHARED + 'Silkscreen-Regular.ttf', 18)
SILK_B = ImageFont.truetype(SHARED + 'Silkscreen-Bold.ttf', 15)

INK = (74, 42, 16)
CREAM = (252, 242, 184)
BADGE, BADGE_EDGE = (192, 112, 42), (122, 62, 24)
TOP, BOTTOM = 975, 2250           # parchment interior
LEFT, RIGHT = 268, 926
TEXT_X, TEXT_W = 338, 580
LINE, GAP = 62, 21

_bible = None
def bible():
    global _bible
    if _bible is None:
        _bible = {b['name'].lower(): b['chapters'] for b in json.load(open(KJV))}
    return _bible

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def height(d, text):
    return len(wrap(d, text, PIX, TEXT_W)) * LINE + GAP

def render(book, chapter, start=None, highlight=(), title=None, lead=420):
    """start=None: scroll so the first highlighted verse sits about `lead` px down."""
    verses = bible()[book.lower()][chapter - 1]
    if start is None:
        md = ImageDraw.Draw(Image.new('RGB', (1, 1)))
        start = highlight[0] if highlight else 1
        while start > 1 and sum(height(md, verses[i - 1]) for i in range(start - 1, highlight[0])) <= lead:
            start -= 1
    im = Image.open(A + '3-reader.png').convert('RGB')
    d = ImageDraw.Draw(im)

    # header pill + verse count
    d.rectangle((492, 664, 722, 734), fill=(217, 217, 210))
    name = (title or f'{book} {chapter}').upper()
    f = SILK
    while d.textlength(name, font=f) > 214 and f.size > 18:   # long book names (2 SAMUEL 23) must fit the pill
        f = ImageFont.truetype(f.path, f.size - 2)
    d.text((607, 699), name, font=f, fill=(40, 46, 40), anchor='mm')
    d.rectangle((262, 815, 420, 845), fill=(54, 81, 54))
    d.text((268, 830), f'{len(verses)} VERSES', font=SILK_S, fill=(201, 201, 167), anchor='lm')

    # parchment
    d.rectangle((LEFT, TOP, RIGHT, BOTTOM), fill=CREAM)
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    y, box = 1010, None
    for n in range(start, len(verses) + 1):
        if y > BOTTOM: break
        lines = wrap(ld, verses[n - 1], PIX, TEXT_W)
        top = y
        bx, by = 275, y + 12
        ld.rectangle((bx, by, bx + 41, by + 41), fill=BADGE_EDGE)
        ld.rectangle((bx + 4, by + 4, bx + 37, by + 37), fill=BADGE)
        ld.text((bx + 21, by + 21), str(n), font=SILK_B, fill=(255, 244, 214), anchor='mm')
        for ln in lines:
            ld.text((TEXT_X, y), ln, font=PIX, fill=INK)
            y += LINE
        if n in highlight:
            b = (TEXT_X - 12, top - 4, RIGHT - 8, y + 4)
            box = b if box is None else (box[0], min(box[1], b[1]), box[2], max(box[3], b[3]))
        y += GAP
    if box:  # yellow marker behind the text
        hl = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle(box, radius=14, fill=(255, 214, 70, 150))
        im = Image.alpha_composite(im.convert('RGBA'), hl)
    im = Image.alpha_composite(im.convert('RGBA'), _clip(layer))

    # soft fade into the tab bar, like the app
    im = im.convert('RGB'); px = im.load()
    orig = Image.open(A + '3-reader.png').convert('RGB').load()
    for yy in range(2150, BOTTOM + 1):
        a = ((yy - 2150) / (BOTTOM - 2150)) ** 1.5
        for xx in range(240, 950):
            r, g, b = px[xx, yy]; R, G, B = orig[xx, 2253]
            px[xx, yy] = (int(r + (R - r) * a), int(g + (G - g) * a), int(b + (B - b) * a))
    return im, box

def _clip(layer):
    m = Image.new('L', layer.size, 0)
    ImageDraw.Draw(m).rectangle((0, TOP, layer.width, BOTTOM), fill=255)
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0)); out.paste(layer, (0, 0), m)
    return out

if __name__ == '__main__':
    import sys   # python3 reader.py "2 Kings" 13 21 out.png
    img, box = render(sys.argv[1], int(sys.argv[2]), highlight=[int(v) for v in sys.argv[3].split(',')])
    img.save(sys.argv[4]); print(box)
