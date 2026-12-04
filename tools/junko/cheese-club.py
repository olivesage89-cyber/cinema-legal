#!/usr/bin/env python3
"""Hiding by the cheese at the church christmas party (Junko format): church fellowship hall at night, christmas tree,
paper snowflakes, a snack table with a red tablecloth. She stands alone at the end of the table "checking her phone"
("CHURCH CHRISTMAS PARTY. I KNOW... NOBODY." -> "PLAN: STAND BY THE CHEESE. LOOK BUSY." -> "CHECKING MY PHONE.
NOBODY TEXTED. STILL." -> "CHEESE CUBE #23. THIS IS MY LIFE NOW.").
A girl in a red sweater walks up behind the table: "ARE YOU ALSO HIDING BY THE CHEESE?" -> "I'M NOT HIDING. I'M GUARDING
IT." -> "...CAN I GUARD IT WITH YOU?" -> 10 MINUTES LATER two more friends: "WAIT. IS THIS THE CHEESE CLUB?" ->
"MEMBERS ONLY. YOU'RE IN."
HUD: TIMES I CHECKED MY PHONE x1 -> x14 -> PEOPLE I KNOW HERE x1 -> x3 + CHEESE CUBES EATEN x2 -> x23 -> x41.
Punchline card, verse (Hebrews 13:2, WEB). app: none (she just walks up).
usage: python3 cheese-club.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
import sys, os, math, subprocess, numpy as np
OUT = sys.argv[1]
CHECK = sys.argv[2] if len(sys.argv) > 2 else None
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib as S
FD = S.FD
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, vgrad, ease, lerp, mix, SS = S.D, S.vgrad, S.ease, S.lerp, S.mix, S.SS
W, H, FPS = 1080, 1920, 30
PW, PH, PY = 1080, 1080, 470
MONT = lambda s: ImageFont.truetype(f'{FD}/montserrat-latin-700-normal.ttf', int(s))
PIX = lambda s: ImageFont.truetype(f'{FD}/pixelify-sans-latin-700-normal.ttf', int(s))
INTER = S.F

ENTER, ARRIVE, LATER, PUNCH, VERSE, TOTAL = 10.3, 11.7, 18.1, 23.3, 27.1, 31.6
THINK = [(0.4, 'CHURCH CHRISTMAS PARTY.\nI KNOW... NOBODY.'), (2.9, 'PLAN: STAND BY THE\nCHEESE. LOOK BUSY.'),
         (5.4, 'CHECKING MY PHONE.\nNOBODY TEXTED. STILL.'), (7.9, 'CHEESE CUBE #23.\nTHIS IS MY LIFE NOW.')]
SAYS = [(ARRIVE + 0.1, 'ARE YOU ALSO HIDING\nBY THE CHEESE?', 'f1'), (14.0, "I'M NOT HIDING.\nI'M GUARDING IT.", 'me'),
        (16.0, '...CAN I GUARD IT\nWITH YOU?', 'f1'), (19.0, 'WAIT. IS THIS THE\nCHEESE CLUB?', 'f2'),
        (21.0, "MEMBERS ONLY.\nYOU'RE IN.", 'me')]
END_SAY = PUNCH - 0.2
PHONE = [(0, 1), (2.9, 4), (5.4, 9), (7.9, 14)]
CHEESE = [(0, 2), (3.1, 9), (5.6, 17), (8.1, 23), (LATER, 41)]
MX, MY, MS = 420, 955, 165            # her: x, feet y, size
F1X, F1Y, F1S = 760, 868, 156          # red-sweater friend (behind the table)
F2X, F3X = 960, 200                    # green (behind the table) + purple (by the tree) after LATER
FL = 690
TX0, TT = 560, 735                     # table: left edge, top y
RED, GREEN, PURPLE = (200, 66, 70), (92, 150, 112), (150, 112, 190)

def phone_n(t): return [v for a, v in PHONE if t >= a][-1]
def cheese_n(t): return [v for a, v in CHEESE if t >= a][-1]

def snowflake(d, x, y, r, col):
    for a in (0, 60, 120):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([(x - ca * r, y - sa * r), (x + ca * r, y + sa * r)], col, 4)
        for sgn in (-1, 1):
            bx, by = x + sgn * ca * r * 0.55, y + sgn * sa * r * 0.55
            for b in (-40, 40):
                cb, sb = math.cos(math.radians(a + b)), math.sin(math.radians(a + b))
                d.line([(bx, by), (bx + sgn * cb * r * 0.3, by + sgn * sb * r * 0.3)], col, 3)

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ARRIVE) / 2.0) * 0.7 + ease((t - LATER) / 0.6) * 0.3
    # wall: cool dim hall -> warm once she's not alone
    im.paste(vgrad(PW * SS, FL * SS, mix((118, 116, 142), (236, 204, 164), warm), mix((96, 94, 120), (212, 172, 132), warm)), (0, 0))
    # wood wainscoting
    d.rect([0, 520, PW, FL], mix((92, 74, 70), (166, 116, 80), warm))
    for xx in range(0, PW, 90): d.rect([xx + 10, 536, xx + 80, FL - 16], None, r=4, outline=mix((78, 62, 60), (144, 98, 66), warm), width=3)
    d.rect([0, 512, PW, 524], mix((110, 90, 84), (186, 134, 96), warm))
    # linoleum floor
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((112, 108, 118), (198, 176, 150), warm), mix((76, 72, 82), (150, 126, 104), warm)), (0, FL * SS))
    for i in range(8): d.line([(0, FL + 22 + i * i * 7 + i * 14), (PW, FL + 22 + i * i * 7 + i * 14)], mix((98, 94, 104), (180, 158, 132), warm), 3)
    for i in range(-6, 8): d.line([(540 + i * 90, FL), (540 + i * 260, PH)], mix((98, 94, 104), (180, 158, 132), warm), 3)
    # window, snowing
    S.window(d, 800, 150, 220, 290, (236, 230, 220), (24, 32, 64), (60, 70, 110), t, night=True, panel=im)
    for i in range(26):
        sx = 808 + (i * 47) % 204 + 6 * math.sin(t * 1.3 + i); sy = 158 + (i * 83 + t * (26 + i % 5 * 6)) % 276
        d.cap(sx, sy, 2.5 + (i % 3), (240, 244, 255))
    d.rect([800, 436, 1020, 450], (236, 230, 220), r=4)
    # MERRY CHRISTMAS pennant banner
    letters = 'MERRY CHRISTMAS'; bx0, bw = 300, 31
    pts = [(bx0 + i * bw, 54 + math.sin(i / 14 * math.pi) * 22) for i in range(16)]
    d.line(pts, (90, 70, 60), 3)
    for i, ch in enumerate(letters):
        if ch == ' ': continue
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]; col = [RED, (70, 140, 96), (226, 178, 70)][i % 3]
        sw = math.sin(t * 2 + i) * 2
        d.poly([(x1 + 2, y1), (x2 - 2, y2), ((x1 + x2) / 2 + sw, (y1 + y2) / 2 + 46)], col)
        f = INTER('800', 17 * SS); tw = f.getlength(ch) / SS
        d.text(((x1 + x2) / 2 - tw / 2 + sw * 0.3, (y1 + y2) / 2 + 2), ch, f, (255, 250, 240))
    # paper snowflakes
    for (x, y, r) in ((330, 230, 26), (440, 160, 20), (560, 250, 30), (690, 170, 22), (650, 360, 18), (360, 380, 18)):
        snowflake(d, x, y + 4 * math.sin(t * 1.4 + x), r, (250, 250, 252))
    # christmas tree
    TXC = 150
    d.rect([TXC - 16, 610, TXC + 16, FL], (110, 76, 52))
    for i, (ty, hw, hh) in enumerate(((210, 70, 140), (290, 100, 150), (380, 130, 170), (470, 150, 170))):
        d.poly([(TXC, ty), (TXC - hw, ty + hh), (TXC + hw, ty + hh)], (46, 112, 74) if i % 2 else (56, 126, 84))
    for i in range(26):
        lx = TXC + ((i * 37) % 200 - 100) * (0.25 + 0.75 * (i % 9) / 9); ly = 240 + (i % 9) * 44 + (i * 13) % 20
        if abs(lx - TXC) > (ly - 200) * 0.38: lx = TXC + (lx - TXC) * 0.5
        tw = 0.6 + 0.4 * math.sin(t * 4 + i * 1.7); c = [(255, 210, 120), (255, 120, 110), (140, 200, 255), (255, 240, 170)][i % 4]
        d.cap(lx, ly, 6, tuple(int(v * tw) for v in c)); G(lx, ly, 20, tuple(int(v * 0.5 * tw) for v in c))
    star = [(TXC + math.cos(math.radians(-90 + k * 36)) * (30 if k % 2 == 0 else 13), 202 + math.sin(math.radians(-90 + k * 36)) * (30 if k % 2 == 0 else 13)) for k in range(10)]
    d.poly(star, (250, 210, 90)); G(TXC, 202, 60, (120, 100, 40))
    for (gx, gw, gh, gc) in ((70, 70, 54, RED), (150, 60, 70, (90, 140, 200)), (215, 64, 48, (230, 190, 90))):
        d.rect([gx - gw / 2, FL + 20 - gh, gx + gw / 2, FL + 20], gc, r=4); d.rect([gx - 5, FL + 20 - gh, gx + 5, FL + 20], (250, 246, 236))
    # string lights over the hall
    S.string_lights(d, _GD(gd, k4), 280, 790, 100, t)
    # background crowd: little mingling groups, drawn faint
    lay = im.copy(); dl = D(lay)
    for (x, sh, hs, sd, tl) in ((520, (110, 120, 170), 'bob', 1, 0.1), (588, (170, 110, 90), 'long', 2, -0.1), (654, (120, 150, 120), 'bun', 3, 0.05),
                                (900, (180, 150, 90), 'long', 4, 0.12), (966, (120, 110, 150), 'bob', 5, -0.1)):
        S.person(dl, x, FL + 18, 88, sh, 'walk', 'laugh' if int(t * 0.6 + sd) % 3 == 0 else 'smile', None, (hs, None), 0.0, sd, 'lap',
                 head_tilt=tl + 0.06 * math.sin(t * 3 + sd))
    im = Image.blend(im, lay, 0.55); d = D(im)
    # friends behind the table (drawn before the table so it hides their legs)
    if t >= ENTER:
        kf = ease((t - ENTER) / (ARRIVE - ENTER)); fx = lerp(1180, F1X, kf); walking = t < ARRIVE
        laugh = t >= 14.6
        S.person(d, fx, F1Y, F1S, RED, 'walk', 'laugh' if laugh else 'smile', None, ('long', None), t if walking else 0.0, 3, 'lap',
                 head_tilt=(-0.08 if not laugh else 0.07 * math.sin(t * 11)))
        # sweater snowflake
        snowflake(d, fx, F1Y - F1S * 1.45, 12, (250, 246, 240))
    if t >= LATER:
        S.person(d, F2X, F1Y, F1S, GREEN, 'walk', 'laugh' if t >= 21.0 else 'smile', None, ('bun', None), 0.0, 5, 'lap',
                 head_tilt=-0.1 if t < 21 else 0.07 * math.sin(t * 12 + 1))
    # snack table
    d.rect([TX0, TT - 14, PW + 20, TT + 8], (250, 246, 238), r=6)          # top (white runner)
    d.rect([TX0 - 4, TT + 6, PW + 20, TT + 158], RED)                         # red tablecloth
    for xx in range(TX0, PW + 20, 40): d.pie([xx, TT + 140, xx + 40, TT + 176], 0, 180, RED)
    d.rect([TX0 - 4, TT + 6, PW + 20, TT + 22], (250, 246, 238))
    for xx in range(TX0 + 20, PW, 80): d.line([(xx, TT + 40), (xx, TT + 148)], (176, 52, 58), 3)
    # cheese board (empties as she eats)
    d.rect([606, TT - 32, 810, TT - 14], (176, 124, 76), r=6)
    left = 26 if t >= LATER else max(3, 26 - cheese_n(t))
    for j in range(left):
        row, col = divmod(j, 13); cx = 620 + col * 14.5; cy = TT - 46 - row * 14
        d.rect([cx, cy, cx + 12, cy + 12], (246, 204, 84), r=2); d.line([(cx + 6, cy), (cx + 6, cy - 12)], (210, 180, 140), 2)
    # punch bowl + cups + cookies
    d.chord([840, TT - 80, 960, TT - 6], 0, 180, (214, 226, 236)); d.chord([846, TT - 72, 954, TT - 14], 0, 180, (220, 70, 86))
    d.rect([886, TT - 18, 914, TT - 10], (214, 226, 236))
    for k in range(4): d.rect([975 + k * 4, TT - 40 - k * 8, 1005 + k * 4, TT - 14 - k * 8], (240, 90, 90) if k % 2 else (250, 120, 120), r=3)
    d.ell([1010, TT - 26, 1076, TT - 12], (250, 250, 250))
    for k in range(5): d.cap(1022 + k * 11, TT - 26 - (k % 2) * 6, 9, (214, 160, 96))
    # purple friend by the tree (front)
    if t >= LATER:
        S.person(d, F3X, 965, 160, PURPLE, 'walk', 'laugh' if t >= 21.0 else 'smile', None, ('bob', None), 0.0, 7, 'lap',
                 head_tilt=0.08 * math.sin(t * 10) if t >= 21 else 0.05)
    # her
    holding = t < ARRIVE + 1.2
    if t < ENTER: mood, tilt = 'sad', 0.1 + 0.04 * math.sin(t * 1.3)
    elif t < ARRIVE + 1.2: mood, tilt = 'flat', 0.14
    elif t < LATER: mood, tilt = 'smile', 0.12 if t < 16 else 0.06 * math.sin(t * 10)
    else: mood, tilt = 'laugh', 0.07 * math.sin(t * 12)
    hand = S.person(d, MX, MY, MS, None, 'walk', mood, None, ('bun', None), 0.0, 1, 'phone' if holding else 'lap', head_tilt=tilt)
    if holding:
        hx, hy = hand
        d.rect([hx - 22, hy - 40, hx + 22, hy + 30], (30, 30, 36), r=7); d.rect([hx - 18, hy - 35, hx + 18, hy + 25], (150, 190, 236), r=5)
        G(hx, hy - 10, 70, (40, 54, 70))
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))
    im = im.resize((PW, PH), Image.LANCZOS)
    if LATER <= t < LATER + 1.4:
        a = ease((t - LATER) / 0.2) * (1 - ease((t - LATER - 1.1) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = '10 MINUTES LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 26, x0 + tw + 26, 92], radius=30, fill=mix((220, 190, 150), (14, 14, 20), a))
        dd.text((x0, 36), s, font=f, fill=mix((220, 190, 150), (250, 250, 250), a))
    return im

class _GD:
    """lets string_lights() draw its glow onto the quarter-size glow layer"""
    def __init__(s, gd, k): s.gd, s.k = gd, k
    def cap(s, x, y, r, c): s.gd.ellipse([(x - r) * s.k, (y - r) * s.k, (x + r) * s.k, (y + r) * s.k], fill=c)

def bubble(im, cx, y, text, k, kind='think', target=None):
    if k <= 0: return
    d = ImageDraw.Draw(im); f = MONT(44); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); w, h = tw + 76, 58 * len(lines) + 48
    cx = min(max(cx, w / 2 + 30), W - w / 2 - 30)
    tail = 0.5 if target is None else min(0.85, max(0.15, (target - (cx - w / 2)) / w))
    sc = 0.6 + 0.4 * ease(k / 0.6) + 0.06 * math.sin(min(k, 1) * math.pi)
    lay = Image.new('RGBA', (int(w + 20), int(h + 80)), (0, 0, 0, 0)); L = ImageDraw.Draw(lay)
    if kind == 'think': fill, ol = (255, 255, 255), (232, 96, 120)
    elif kind == 'co': fill, ol = (255, 228, 140), (90, 70, 20)
    else: fill, ol = (140, 200, 240), (20, 40, 70)
    L.rounded_rectangle([6, 6, w + 6, h + 6], radius=34, fill=fill, outline=ol, width=6)
    for i, l in enumerate(lines):
        lw = L.textlength(l, font=f); L.text((6 + (w - lw) / 2, 30 + i * 58), l, font=f, fill=(24, 22, 26))
    if kind == 'think':
        for cx2, cy2, r in ((w * tail, h + 26, 13), (w * tail + w * 0.03, h + 56, 8)): L.ellipse([cx2 - r, cy2 - r, cx2 + r, cy2 + r], fill=fill, outline=ol, width=4)
    else:
        tx = w * tail; L.polygon([(tx - 18, h + 2), (tx + 18, h + 2), (tx - 4, h + 44)], fill=fill)
        L.line([(tx - 18, h + 6), (tx - 4, h + 44), (tx + 18, h + 6)], fill=ol, width=6)
    lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))), Image.LANCZOS)
    im.paste(lay, (int(cx - lay.width / 2), int(y + (1 - sc) * h)), lay)

def hud(im, t):
    d = ImageDraw.Draw(im)
    def pulse(ts):
        m = min([abs(t - x) for x in ts] + [9]); return 1 + 0.25 * max(0, 1 - m / 0.25)
    if t < ARRIVE:
        n = phone_n(t)
        Lh = ('TIMES I CHECKED MY PHONE', f'x{n}', (240, 80, 80), pulse([a for a, _ in PHONE[1:]]),
              [(240, 80, 80) if i < n else (50, 50, 60) for i in range(14)], 14)
    else:
        n = 3 if t >= LATER else 1
        Lh = ('PEOPLE I KNOW HERE', f'x{n}', (90, 220, 120), pulse([ARRIVE, LATER]),
              [(90, 220, 120) if i < n else (50, 50, 60) for i in range(3)], 3)
    c = cheese_n(t); ccol = (247, 184, 58)
    R = ('CHEESE CUBES EATEN', f'x{c}', ccol, pulse([a for a, _ in CHEESE[1:]]),
         [ccol if i < round(c / 41 * 10) else (50, 50, 60) for i in range(10)], 10)
    for cx, (lab, val, col, pz, sq, nsq) in ((290, Lh), (790, R)):
        f = PIX(30)
        while d.textlength(lab, font=f) > 470: f = PIX(f.size - 1)
        tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz); tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        x0 = cx - (nsq * 26 - 6) / 2
        for i in range(nsq):
            x = x0 + i * 26; d.rounded_rectangle([x, 352, x + 20, 372], radius=4, fill=sq[i])
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    sc = room(min(T, PUNCH))
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    hud(im, T)
    BY = PY + 150
    for j, (tt, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else ENTER + 0.6
        if tt <= T < end: bubble(im, MX + 60, BY + 50, txt, T - tt, 'think', MX + 20)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if j == 2: end = LATER - 0.05
        if not (tt <= T < end): continue
        if who == 'f1': bubble(im, F1X + 60, BY + 20, txt, T - tt, 'co', F1X)
        elif who == 'f2': bubble(im, F2X - 120, BY + 20, txt, T - tt, 'co', F2X)
        else: bubble(im, MX + 40, BY + 70, txt, T - tt, 'say', MX + 20)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('ME, ALONE AT THE PARTY?', (245, 245, 245), 0.2), ('ME + 23 CHEESE CUBES.', (240, 80, 80), 0.7),
                    ('ONE "ARE YOU HIDING TOO?"', (245, 245, 245), 1.6), ('CHEESE CLUB: 4 MEMBERS.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“Don’t forget to show', 'hospitality to strangers,', 'for in doing so, some have', 'entertained angels', 'without knowing it.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 700 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'HEBREWS 13:2'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1170), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, ENTER), ('b', ENTER, LATER), ('c', LATER, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
