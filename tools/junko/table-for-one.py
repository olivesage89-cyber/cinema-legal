#!/usr/bin/env python3
"""Table for one at the trattoria (Junko format).
Scene A: a cozy Italian trattoria at night (TRATTORIA neon, checkered tablecloths, candle in a bottle, pendant lamps).
She sits alone at a table for two, empty chair beside her, a glass of breadsticks. ("TREATING MYSELF. DINNER OUT.
ALONE." -> waiter: "JUST ONE?" -> "THE COUPLE NEXT TO ME IS SHARING SPAGHETTI." -> waiter: "...STILL JUST ONE?" ->
"BREADSTICK #9. THIS IS FINE.")
Bible Meet notification from Sofia: "starving after bible study. where are u??" -> "...AT THE TRATTORIA. TABLE FOR ONE."
-> "SHE SAID: 'ORDER MORE BREADSTICKS.'"
Scene B, 10 MINUTES LATER: tables pushed together, her + 3 friends. green: "TABLE FOR ONE?? NOT ANYMORE." -> waiter:
"SO... STILL JUST ONE?" -> me: "JUST ONE MORE BASKET. MAYBE FIVE." -> red: "SAME TIME NEXT WEEK?"
HUD A: TIMES ASKED "JUST ONE?" x0 -> x1 -> x2 + BREADSTICKS EATEN x2 -> x5 -> x9
HUD B: PEOPLE AT MY TABLE x4 + BREADSTICKS EATEN x9 -> x31
Punchline card, verse (Matthew 18:20, WEB). app: notif (Sofia).
usage: python3 table-for-one.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, LATER, PUNCH, VERSE, TOTAL = 10.2, 15.0, 23.2, 27.0, 31.2
THINK = [(0.3, 'TREATING MYSELF.\nDINNER OUT. ALONE.'), (4.2, 'THE COUPLE NEXT TO ME\nIS SHARING SPAGHETTI.'),
         (8.1, 'BREADSTICK #9.\nTHIS IS FINE.')]
WAITER_A = [(2.2, 'JUST ONE?'), (6.2, '...STILL\nJUST ONE?')]
SAYS = [(11.7, '...AT THE TRATTORIA.\nTABLE FOR ONE.', 'me'), (13.3, "SHE SAID: \"ORDER\nMORE BREADSTICKS.\"", 'me'),
        (15.6, 'TABLE FOR ONE??\nNOT ANYMORE.', 'green'), (17.5, 'SO... STILL\nJUST ONE?', 'waiter'),
        (19.3, 'JUST ONE MORE\nBASKET. MAYBE FIVE.', 'me2'), (21.2, 'SAME TIME\nNEXT WEEK?', 'red')]
ASKED = [(0, 0), (2.4, 1), (6.4, 2)]
STICKS = [(0, 2), (4.2, 5), (8.1, 9)]
MX, MY, MS = 400, 742, 182             # scene A: her (sitting behind her little table)
WX, WY, WS = 900, 905, 176             # waiter (standing), scene A
XB = {'me2': 170, 'green': 380, 'purple': 590, 'red': 800}   # scene B seats
WXB = 990
GREEN, RED, PURPLE, GOLD = (86, 150, 108), (200, 84, 80), (150, 112, 190), (247, 184, 58)
VEST = (46, 44, 52)
FL = 840

def asked_n(t): return [v for a, v in ASKED if t >= a][-1]
def sticks_n(t):
    if t < LATER: return [v for a, v in STICKS if t >= a][-1]
    return int(round(lerp(9, 31, ease((t - 19.5) / 2.2))))

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def checkered(d, x0, y0, x1, y1, sq=26):
    d.rect([x0, y0, x1, y1], (248, 244, 236))
    j = 0
    yy = y0
    while yy < y1:
        xx = x0 + (sq if j % 2 else 0)
        while xx < x1:
            d.rect([xx, yy, min(xx + sq, x1), min(yy + sq, y1)], (200, 70, 66)); xx += sq * 2
        yy += sq; j += 1

def bottle_candle(d, G, x, y, t):
    d.rect([x - 14, y - 52, x + 14, y], (60, 96, 66), r=8); d.rect([x - 6, y - 78, x + 6, y - 50], (60, 96, 66), r=3)
    d.ell([x - 18, y - 32, x + 18, y - 14], (178, 140, 90))     # straw basket
    d.rect([x - 5, y - 104, x + 5, y - 78], (250, 244, 230), r=2)
    fl = 1 + 0.12 * math.sin(t * 13 + x)
    d.ell([x - 5 * fl, y - 124 * 1, x + 5 * fl, y - 104], (255, 210, 110)); d.cap(x, y - 110, 3, (255, 250, 220))
    G(x, y - 112, 70 * fl, (150, 100, 40))

def waiter(d, x, y, s, t, mood='flat', tilt=0.0):
    S.person(d, x, y, s, VEST, 'walk', mood, None, (None, None), 0.0, 9, 'lap', head_tilt=tilt)
    hip = y - s * 0.95
    d.rect([x - s * 0.24, hip - s * 0.08, x + s * 0.24, y - s * 0.34], (250, 250, 248), r=6)    # apron
    d.rect([x - s * 0.06, hip - s * 0.9, x + s * 0.06, hip - s * 0.82], (180, 40, 50), r=3)       # bow tie
    d.rect([x + s * 0.12, hip - s * 0.1, x + s * 0.36, hip + s * 0.18], (252, 252, 240), r=3)     # notepad
    for i in range(3): d.line([(x + s * 0.15, hip - s * 0.04 + i * s * 0.07), (x + s * 0.32, hip - s * 0.04 + i * s * 0.07)], (150, 150, 170), 2)

def room_base(t, warm):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    # terracotta wall + dark wood wainscot
    im.paste(vgrad(PW * SS, FL * SS, mix((128, 72, 62), (196, 104, 74), warm), mix((104, 58, 52), (168, 86, 62), warm)), (0, 0))
    d.rect([0, 520, PW, FL], mix((70, 46, 40), (112, 70, 48), warm))
    for xx in range(0, PW, 108): d.rect([xx + 12, 538, xx + 96, FL - 16], None, r=4, outline=mix((58, 38, 34), (94, 58, 40), warm), width=3)
    d.rect([0, 512, PW, 524], mix((86, 58, 48), (140, 92, 62), warm))
    # tile floor
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((92, 66, 58), (150, 104, 80), warm), mix((52, 38, 36), (96, 64, 50), warm)), (0, FL * SS))
    for i in range(6): d.line([(0, FL + 18 + i * i * 7 + i * 12), (PW, FL + 18 + i * i * 7 + i * 12)], mix((76, 54, 48), (128, 88, 66), warm), 3)
    for i in range(-6, 8): d.line([(540 + i * 100, FL), (540 + i * 280, PH)], mix((76, 54, 48), (128, 88, 66), warm), 3)
    # night window with city lights
    S.window(d, 60, 120, 230, 270, (236, 226, 208), (16, 20, 48), (52, 56, 100), t, panel=im)
    for i in range(9):
        bx = 72 + i * 24; bh = 40 + (i * 37) % 70
        d.rect([bx, 390 - bh, bx + 20, 384], (30, 34, 60))
        for wy in range(int(390 - bh + 8), 380, 14):
            if (i + wy) % 3: d.rect([bx + 6, wy, bx + 12, wy + 6], (250, 214, 130))
    d.rect([46, 390, 304, 404], (236, 226, 208), r=4)
    # TRATTORIA neon
    f = INTER('800', 46 * SS); s = 'TRATTORIA'; tw = f.getlength(s) / SS
    nx = 640 - tw / 2
    d.rect([nx - 26, 96, nx + tw + 26, 170], (54, 34, 32), r=14)
    fl = 0.85 + 0.15 * math.sin(t * 7)
    d.text((nx, 104), s, f, mix((255, 170, 120), (255, 236, 210), fl * 0.6)); G(640, 134, 200, (110, 60, 30))
    # framed pictures
    S.frames_on_wall(d, [(420, 230, 130, 160, (96, 64, 44), (110, 160, 200)), (580, 260, 100, 100, (96, 64, 44), (226, 180, 110)),
                         (710, 230, 120, 150, (96, 64, 44), (120, 150, 104))])
    # pendant lamps
    for lx in (260, 640, 1000):
        d.line([(lx, 0), (lx, 60)], (40, 30, 28), 3); d.chord([lx - 46, 40, lx + 46, 96], 180, 360, (210, 160, 70))
        d.ell([lx - 14, 60, lx + 14, 78], (255, 236, 180)); G(lx, 110, 170, (120, 84, 36))
    # hanging garlic / herbs + shelf of bottles (right)
    d.rect([880, 300, 1060, 314], (96, 64, 44))
    for i, c in enumerate([(70, 110, 70), (120, 50, 60), (70, 110, 70), (200, 160, 70), (120, 50, 60)]):
        bx = 896 + i * 34; d.rect([bx, 238, bx + 20, 300], c, r=6); d.rect([bx + 6, 220, bx + 14, 240], c, r=2)
    return im, d, G, glow

def couple(im, t):
    """background couple sharing spaghetti, drawn faint"""
    lay = im.copy(); dl = D(lay)
    sway = math.sin(t * 1.5) * 0.04
    S.person(dl, 120, 612, 104, (180, 110, 90), 'sit', 'smile', None, ('long', None), t, 11, 'lap', head_tilt=0.28 + sway)
    S.person(dl, 248, 612, 108, (90, 110, 150), 'sit', 'smile', None, (None, None), t, 12, 'lap', head_tilt=-0.28 - sway)
    checkered(dl, 70, 570, 300, 586, 12)
    dl.rect([70, 586, 300, 640], (200, 70, 66)); dl.rect([170, 640, 200, FL], (70, 50, 40))
    dl.ell([150, 556, 220, 576], (250, 250, 250)); dl.ell([158, 552, 212, 568], (236, 196, 110)); dl.cap(185, 556, 6, (200, 60, 50))
    # floating heart
    ph = (t * 0.45) % 1
    if ph < 0.7:
        hx, hy, r = 184, 470 - ph * 60, 10
        dl.cap(hx - r * 0.6, hy, r * 0.75, (236, 90, 110)); dl.cap(hx + r * 0.6, hy, r * 0.75, (236, 90, 110))
        dl.poly([(hx - r * 1.3, hy + 2), (hx + r * 1.3, hy + 2), (hx, hy + r * 1.6)], (236, 90, 110))
    return Image.blend(im, lay, 0.7)

def breadstick_glass(d, x, y, n):
    for i in range(n):
        a = (i - (n - 1) / 2) * 0.12
        d.line([(x, y - 10), (x + math.sin(a) * 80, y - 10 - math.cos(a) * 80)], (226, 186, 120), 7)
    d.rect([x - 22, y - 50, x + 22, y], (210, 226, 236), r=6)

def scene_a(t):
    warm = 0.35 + 0.65 * ease((t - BUZZ - 1.0) / 1.6)
    im, d, G, glow = room_base(t, warm)
    im = couple(im, t); d = D(im)
    # waiter stands at right, pad in hand
    wmood = 'flat'
    waiter(d, WX, WY, WS, t, wmood, tilt=-0.12 if (2.2 <= t < 4.0 or 6.2 <= t < 8.0) else 0.0)
    # empty chair (right of her table)
    d.rect([640, 560, 662, FL], (110, 70, 46), r=8); d.rect([618, 556, 690, 574], (110, 70, 46), r=6)
    d.rect([600, 700, 700, 720], (110, 70, 46), r=6); d.rect([684, 716, 700, FL], (92, 58, 40))
    # her
    holding_phone = BUZZ + 0.9 <= t < LATER
    if t < 2.2: mood, tilt = 'flat', 0.02
    elif t < BUZZ + 1.0: mood, tilt = 'sad', 0.1 + 0.03 * math.sin(t * 1.6)
    else: mood, tilt = 'smile', -0.03 + 0.05 * math.sin(t * 8)
    hx, hy = S.person(d, MX, MY, MS, None, 'sit', mood, None, ('bun', None), t, 1, 'phone', head_tilt=tilt)
    # her table (for two)
    TT = 640
    checkered(d, 240, TT, 600, TT + 22, 18)
    d.rect([240, TT + 22, 600, TT + 120], (200, 70, 66))
    for xx in range(240, 600, 36): d.pie([xx, TT + 104, xx + 36, TT + 136], 0, 180, (200, 70, 66))
    d.rect([405, TT + 132, 435, FL], (70, 50, 40)); d.ell([370, FL - 10, 470, FL + 8], (70, 50, 40))
    # empty plate opposite side + her plate
    d.ell([470, TT - 6, 580, TT + 16], (250, 250, 250)); d.ell([268, TT - 6, 360, TT + 14], (250, 250, 250))
    bottle_candle(d, G, 520, TT + 2, t)
    breadstick_glass(d, 300, TT + 6, max(1, 10 - sticks_n(t)))
    # phone on table / in hand / breadstick in hand
    if holding_phone:
        d.rect([hx - 24, hy - 42, hx + 24, hy + 32], (40, 40, 50), r=8); d.rect([hx - 19, hy - 37, hx + 19, hy + 27], (150, 190, 240), r=6); G(hx, hy, 60, (30, 44, 74))
    else:
        a = 0.5 + 0.15 * math.sin(t * 3)
        d.line([(hx - 6, hy + 10), (hx + math.sin(a) * 70, hy + 10 - math.cos(a) * 70)], (226, 186, 120), 9)
        jit = math.sin(t * 90) * 3 if BUZZ <= t < BUZZ + 0.9 else 0
        lit = BUZZ <= t
        d.rect([360 + jit, TT - 2, 412 + jit, TT + 10], (230, 240, 255) if lit else (40, 40, 50), r=4)
        if lit: G(386, TT + 4, 60, (80, 110, 180))
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.4) / 0.4))
        if kk > 0:
            big = im.resize((PW * SS, PH * SS)); S.notif(D(big), big, 220, 50, kk, 'Sofia', 'starving after bible study. where are u??')
            im = big.resize((PW, PH), Image.LANCZOS)
    return im

def scene_b(t):
    im, d, G, glow = room_base(t, 1.0)
    class GL:
        @staticmethod
        def cap(x, y, r, c): G(x, y, r, c)
    S.string_lights(d, GL, 300, 1080, 190, t)
    laughing = t >= 21.6
    def mood_for(who):
        if laughing: return 'laugh'
        if who == 'me2' and 17.5 <= t < 19.3: return 'flat'
        return 'smile'
    def tilt(seed): return 0.07 * math.sin(t * 11 + seed) if laughing else -0.03 + 0.02 * math.sin(t * 2 + seed)
    SY = 742
    S.person(d, XB['me2'], SY, 172, None, 'sit', mood_for('me2'), None, ('bun', None), t, 1, 'lap', head_tilt=tilt(0))
    S.person(d, XB['green'], SY, 164, GREEN, 'sit', mood_for('green'), None, ('long', None), t, 3, 'lap', head_tilt=tilt(1))
    S.person(d, XB['purple'], SY, 164, PURPLE, 'sit', mood_for('purple'), None, ('bob', None), t, 5, 'lap', head_tilt=tilt(2))
    S.person(d, XB['red'], SY, 166, RED, 'sit', mood_for('red'), None, ('bun', None), t, 4, 'lap', head_tilt=tilt(3))
    waiter(d, WXB, 905, 168, t, 'laugh' if laughing else ('smile' if t >= 19.3 else 'flat'), tilt=0.06 * math.sin(t * 9) if laughing else -0.1)
    # long pushed-together table
    TT = 640
    checkered(d, 40, TT, 900, TT + 22, 18)
    d.rect([40, TT + 22, 900, TT + 120], (200, 70, 66))
    for xx in range(40, 900, 36): d.pie([xx, TT + 104, xx + 36, TT + 136], 0, 180, (200, 70, 66))
    d.line([(470, TT), (470, TT + 128)], (170, 56, 54), 3)   # seam where the tables meet
    for lx in (90, 440, 500, 850): d.rect([lx, TT + 132, lx + 22, FL], (70, 50, 40))
    # plates of pasta, candles, breadstick glasses + baskets
    for px in (170, 380, 590, 800):
        d.ell([px - 52, TT - 8, px + 52, TT + 14], (250, 250, 250)); d.ell([px - 36, TT - 12, px + 36, TT + 6], (236, 196, 110)); d.cap(px, TT - 8, 7, (200, 60, 50))
    bottle_candle(d, G, 275, TT + 2, t); bottle_candle(d, G, 695, TT + 2, t)
    n_b = 1 + int(ease((t - 19.6) / 1.6) * 4)
    for i in range(n_b):
        bx = 480 + (i - (n_b - 1) / 2) * 46 if n_b > 1 else 485
        k = ease((t - 19.6 - i * 0.35) / 0.3) if i else 1
        if k <= 0: continue
        by = TT + 4 - (1 - k) * 60
        d.chord([bx - 26, by - 24, bx + 26, by + 4], 0, 180, (178, 130, 78))
        for j in range(4): d.line([(bx - 15 + j * 10, by - 8), (bx - 22 + j * 14, by - 46)], (226, 186, 120), 6)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if LATER <= t < LATER + 1.5:
        a = ease((t - LATER) / 0.2) * (1 - ease((t - LATER - 1.2) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = '10 MINUTES LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 26, x0 + tw + 26, 92], radius=30, fill=mix((196, 104, 74), (14, 14, 20), a))
        dd.text((x0, 36), s, font=f, fill=mix((196, 104, 74), (250, 250, 250), a))
    return im

def bubble(im, cx, y, text, k, kind='think', target=None):
    if k <= 0: return
    d = ImageDraw.Draw(im); f = MONT(44); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); w, h = tw + 76, 58 * len(lines) + 48
    cx = min(max(cx, w / 2 + 30), W - w / 2 - 30)
    tail = 0.5 if target is None else min(0.85, max(0.15, (target - (cx - w / 2)) / w))
    sc = 0.6 + 0.4 * ease(k / 0.6) + 0.06 * math.sin(min(k, 1) * math.pi)
    lay = Image.new('RGBA', (int(w + 20), int(h + 80)), (0, 0, 0, 0)); L = ImageDraw.Draw(lay)
    if kind == 'think': fill, ol = (255, 255, 255), (232, 96, 120)
    elif kind == 'green': fill, ol = (196, 236, 204), (30, 90, 50)
    elif kind == 'red': fill, ol = (250, 200, 196), (120, 34, 30)
    elif kind == 'waiter': fill, ol = (232, 232, 236), (50, 50, 60)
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
    if t < LATER:
        n = asked_n(t)
        Lh = ('TIMES ASKED "JUST ONE?"', f'x{n}', (240, 80, 80), pulse([2.4, 6.4]), [(240, 80, 80) if i < n else (50, 50, 60) for i in range(3)], 3)
    else:
        Lh = ('PEOPLE AT MY TABLE', 'x4', (90, 220, 120), pulse([LATER + 0.4]), [(90, 220, 120) if i < 4 else (50, 50, 60) for i in range(4)], 4)
    c = sticks_n(t)
    R = ('BREADSTICKS EATEN', f'x{c}', GOLD, pulse([4.2, 8.1] + ([21.7] if c == 31 else [])),
         [GOLD if i < max(1, round(c / 31 * 10)) else (50, 50, 60) for i in range(10)], 10)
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
    tt = min(T, PUNCH)
    sc = scene_a(tt) if tt < LATER else scene_b(tt)
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    if LATER - 0.25 <= T < LATER + 0.25:
        a = 1 - abs(T - LATER) / 0.25; im = Image.blend(im, Image.new('RGB', (W, H), (10, 10, 14)), a * 0.9)
    hud(im, T)
    BY = PY + 150
    for j, (t0, txt) in enumerate(THINK):
        end = (THINK[j + 1][0] - 0.1) if j + 1 < len(THINK) else BUZZ - 0.05
        if j == 0: end = 2.1
        if j == 1: end = 6.1
        if t0 <= T < end: bubble(im, MX + 110, BY + 40, txt, T - t0, 'think', MX + 20)
    for t0, txt in WAITER_A:
        if t0 <= T < t0 + 1.9: bubble(im, WX - 40, BY + 90, txt, T - t0, 'waiter', WX - 10)
    for j, (t0, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else PUNCH - 0.2
        if j == 1: end = LATER - 0.3
        if not (t0 <= T < end): continue
        if who == 'me': bubble(im, MX + 110, BY + 80, txt, T - t0, 'say', MX + 20)
        elif who == 'me2': bubble(im, XB['me2'] + 160, BY + 15, txt, T - t0, 'say', XB['me2'])
        elif who == 'waiter': bubble(im, WXB - 120, BY + 80, txt, T - t0, 'waiter', WXB - 10)
        else: bubble(im, XB[who], BY + 50, txt, T - t0, who, XB[who])
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('TABLE FOR ONE?', (245, 245, 245), 0.2), ('9 BREADSTICKS. VERY AWKWARD.', (240, 80, 80), 0.7),
                    ('TABLE FOR FOUR?', (245, 245, 245), 1.6), ('31 BREADSTICKS. NO REGRETS.', GOLD, 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“For where two or three', 'are gathered together', 'in my name, there I am', 'in the middle of them.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 730 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'MATTHEW 18:20'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1110), r, font=fr, fill=mix((8, 8, 12), GOLD, ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, BUZZ), ('b', BUZZ, LATER), ('c', LATER, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
