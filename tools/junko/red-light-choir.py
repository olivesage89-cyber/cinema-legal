#!/usr/bin/env python3
"""Red light choir (Junko format): city street at night, stopped at a red light in her teal car, singing a worship song
at full volume, alone. HUD: SAME SONG ON REPEAT x1 -> x9 + PEOPLE STARING AT ME x0 -> x3 (people waiting on the corner).
Ava's notification ("are you the teal car singing at 5th & main??") -> camera pulls back, Ava's yellow car slides into the
next lane, singing the same song -> counter flips to PEOPLE SINGING WITH ME x1 -> x4 (the starers join in). Light turns
green: "WAFFLES? FOLLOW ME." Punchline card, verse (Psalm 34:3). app: notif.
usage: python3 red-light-choir.py <outdir> [check t1,t2,..]   -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

# timeline
SONG = [(0.6, 1), (3.4, 3), (8.8, 6), (17.8, 9)]
STARE = [(6.2, 1), (8.8, 3)]
BUZZ, PULL, FSING = 11.4, 14.0, 15.6
JOIN = [(15.9, 1), (19.0, 2), (19.3, 3), (19.6, 4)]
GREEN, PUNCH, VERSE, TOTAL = 21.0, 23.2, 27.0, 30.4
BY0 = 1040; SC = 0.74                      # car base y + scale (1x canvas coords)
HER_X, AVA_X1 = 805, 265                   # car centres
DXO = 650                                  # driver x inside car (pray-for-you geometry)
TEAL, TEAL2 = (86, 146, 156), (66, 120, 130)
YEL, YEL2 = (236, 186, 72), (204, 152, 50)
GREEN_TOP = (92, 150, 112)
Z_IN = (309, 295, 771)                     # zoomed crop (x0, y0, w) on her car

def zoom(t):
    k = ease((t - PULL) / 1.3)
    return tuple(lerp(a, b, k) for a, b in zip(Z_IN, (40, 60, 1000)))

def head_x(cx): return cx + (DXO - 540) * SC
def to_screen(x, t):
    x0, y0, w = zoom(t); return (x - x0) * 1080 / w

def nsong(t): return max([n for tt, n in SONG if t >= tt] + [0])
def nstare(t): return max([n for tt, n in STARE if t >= tt] + [0])
def njoin(t): return max([n for tt, n in JOIN if t >= tt] + [0])
def ava_x(t): return lerp(-420, AVA_X1, ease((t - PULL - 0.1) / 1.2))

def note(d, x, y, s, col):
    d.ell([x - 9 * s, y - 6 * s, x + 9 * s, y + 6 * s], col)
    d.line([(x + 8 * s, y), (x + 8 * s, y - 34 * s)], col, 4 * s)
    d.line([(x + 8 * s, y - 34 * s), (x + 22 * s, y - 26 * s)], col, 4 * s)

def notes(d, x, y, t, n, col, seed=0, spread=1.0):
    for i in range(n):
        ph = (t * 0.55 + i / n + seed * 0.13) % 1
        if ph < 0.05: continue
        s = 1.25 * (1 - ph * 0.45) * spread
        nx = x + math.sin(ph * 6 + i * 2.1 + seed) * 34 + (i - n / 2) * 22
        note(d, nx, y - ph * 230, s * 1.5, mix(col, (14, 18, 40), ph ** 2))

def car(im, d, G, cx, s, col, col2, occupant, t, lit):
    P = lambda x, y: (cx + (x - 540) * s, BY0 + (y - 836) * s)
    R = lambda b: [*P(b[0], b[1]), *P(b[2], b[3])]
    PP = lambda pts: [P(x, y) for x, y in pts]
    inner = im.copy(); di = D(inner)
    di.rect(R([200, 340, 880, 640]), mix((34, 32, 48), (70, 40, 50), lit))
    di.poly(PP([(360, 372), (720, 372), (740, 452), (340, 452)]), (40, 44, 78))
    for sx in (430, DXO):
        di.rect(R([sx - 72, 432, sx + 72, 640]), (62, 60, 76), r=30 * s)
        di.rect(R([sx - 38, 396, sx + 38, 436]), (70, 68, 84), r=12 * s)
    occupant(di, P(DXO, 712), 170 * s)
    di.ell(R([DXO - 92, 592, DXO + 92, 650]), None, outline=(26, 26, 32), width=max(1, int(14 * s)))
    ws = PP([(292, 362), (788, 362), (842, 612), (238, 612)])
    m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in ws], fill=255)
    im.paste(inner, (0, 0), m)
    sh = Image.new('L', im.size); sd = ImageDraw.Draw(sh)
    sd.polygon([(x * SS, y * SS) for x, y in ws], fill=22)
    for x0, w0 in ((330, 60), (430, 24), (700, 40)):
        sd.polygon([(v[0] * SS, v[1] * SS) for v in PP([(x0, 362), (x0 + w0, 362), (x0 + w0 - 150, 612), (x0 - 150, 612)])], fill=34)
    sh = Image.fromarray((np.asarray(sh) * (np.asarray(m) > 0)).astype(np.uint8))
    im.paste((210, 225, 245), (0, 0), sh)
    d.rect(R([282, 326, 798, 366]), col, r=20 * s)
    d.line(PP([(292, 362), (238, 612)]), col, 22 * s); d.line(PP([(788, 362), (842, 612)]), col, 22 * s)
    for mx in (196, 884): d.rect(R([mx - 26, 516, mx + 26, 552]), col2, r=10 * s)
    d.poly(PP([(222, 606), (858, 606), (900, 694), (180, 694)]), mix(col, (255, 255, 255), 0.12))
    d.line(PP([(400, 616), (380, 690)]), col2, 3 * s); d.line(PP([(680, 616), (700, 690)]), col2, 3 * s)
    d.rect(R([170, 688, 910, 784]), col, r=34 * s)
    d.rect(R([412, 712, 668, 760]), (44, 46, 52), r=12 * s)
    for k in range(4): d.line(PP([(424, 722 + k * 11), (656, 722 + k * 11)]), (70, 72, 80), 3 * s)
    for hx in (262, 818):
        d.ell(R([hx - 58, 708, hx + 58, 752]), (255, 244, 206)); G(*P(hx, 730), 60, (130, 120, 80))
    d.rect(R([160, 774, 920, 806]), (56, 58, 66), r=12 * s)
    d.rect(R([450, 778, 630, 802]), (236, 236, 228), r=4 * s)
    for wx in (210, 780): d.rect(R([wx, 800, wx + 92, 836]), (20, 20, 24), r=10 * s)
    # red/green light wash on the hood
    G(*P(540, 600), 260 * s, (110, 20, 20) if lit > 0 else (20, 90, 50))

PEDS = [(436, (196, 92, 84), ('long', None), 11), (526, (230, 178, 70), ('bob', None), 12), (656, (90, 118, 176), ('bun', None), 13)]

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    red = t < GREEN
    # sky + skyline
    im.paste(vgrad(PW * SS, 460 * SS, (12, 16, 38), (44, 42, 84)), (0, 0))
    for i in range(16):
        sx, sy = (i * 137) % 1080, 20 + (i * 53) % 150; d.cap(sx, sy, 1.6 + 0.8 * math.sin(t * 3 + i), (230, 230, 255))
    d.cap(170, 90, 34, (238, 236, 214)); G(170, 90, 110, (60, 60, 70))
    rng = np.random.RandomState(4)
    for bx, bw, bh, bc in ((-20, 200, 300, (34, 36, 66)), (170, 150, 220, (44, 44, 78)), (310, 230, 330, (30, 32, 60)), (530, 170, 250, (40, 42, 74)),
                           (690, 210, 360, (32, 34, 62)), (890, 210, 280, (42, 40, 72))):
        top = 440 - bh; d.rect([bx, top, bx + bw, 440], bc)
        for wy in range(int(top) + 22, 420, 40):
            for wx in range(bx + 18, bx + bw - 24, 34):
                if rng.rand() < 0.42: d.rect([wx, wy, wx + 16, wy + 20], (255, 214, 140) if rng.rand() < 0.7 else (170, 200, 255))
    # storefront row
    d.rect([-10, 420, 1090, 596], (86, 60, 66)); d.rect([-10, 410, 1090, 428], (60, 40, 48))
    for i, (x, w_, gl) in enumerate(((20, 300, (255, 222, 160)), (360, 360, (255, 236, 196)), (760, 300, (210, 226, 255)))):
        d.rect([x, 470, x + w_, 590], gl); d.rect([x, 470, x + w_, 590], None, outline=(50, 34, 40), width=6)
        G(x + w_ / 2, 530, w_ * 0.55, (70, 56, 34))
        for j in range(int(w_ // 60)): d.rect([x + 14 + j * 60, 548 - (j % 2) * 16, x + 52 + j * 60, 590], mix((180, 90, 80), (90, 140, 110), (j % 3) / 2), r=4)
    # neon DINER sign
    f = MONT(40 * SS); tw = d.d.textlength('DINER', font=f) / SS
    d.rect([540 - tw / 2 - 22, 432, 540 + tw / 2 + 22, 466], (40, 24, 34), r=8); d.text((540 - tw / 2, 426), 'DINER', f, (255, 120, 170)); G(540, 450, 150, (120, 30, 70))
    S.string_lights(d, type('g', (), {'cap': staticmethod(lambda x, y, r, c: G(x, y, r * 0.7, c))}), 0, 1080, 418, t)
    for wx in (180, 900):  # wreaths
        d.ell([wx - 24, 434, wx + 24, 482], None, outline=(60, 130, 80), width=10); d.cap(wx, 480, 6, (220, 60, 60))
    # sidewalk + road
    d.rect([-10, 590, 1090, 632], (120, 116, 128)); d.rect([-10, 626, 1090, 638], (90, 88, 100))
    im.paste(vgrad(PW * SS, (PH - 638) * SS, (58, 56, 70), (34, 34, 44)), (0, 638 * SS))
    for k in range(6): d.line([(540, 660 + k * 70), (540, 690 + k * 70)], (230, 200, 110), 7)
    for k in range(9): d.rect([30 + k * 122, 1050, 110 + k * 122, 1080], (190, 190, 196))
    # pedestrians on the corner
    for i, (px, sh, hr, sd) in enumerate(PEDS):
        stare = t >= STARE[0][0] if i == 0 else t >= STARE[1][0]
        joined = t >= JOIN[i + 1][0]
        if joined: mood, tilt, arm, tt = 'laugh', 0.18 * math.sin(t * 7 + i), 'link', t
        elif stare: mood, tilt, arm, tt = 'flat', 0.38 * (1 if px < HER_X else 1), 'lap', 0.0
        else: mood, tilt, arm, tt = 'sad', 0.0, 'phone', 0.0
        hd = S.person(d, px, 612, 54, sh, 'walk', mood, None, hr, tt, sd, arm, head_tilt=tilt)
        if hd and arm == 'phone': d.rect([hd[0] - 7, hd[1] - 12, hd[0] + 7, hd[1] + 9], (200, 220, 255), r=3); G(hd[0], hd[1], 22, (40, 60, 110))
        if joined: notes(d, px, 470, t, 2, (255, 214, 120), seed=i, spread=0.7)
        elif stare:
            fx = MONT(34 * SS); d.text((px + 6, 448 + 3 * math.sin(t * 9 + i)), '!', fx, (255, 90, 90))
    # streetlamp
    d.rect([1040, 300, 1052, 632], (50, 50, 62)); d.rect([990, 292, 1052, 306], (50, 50, 62), r=6); d.ell([990, 300, 1030, 314], (255, 240, 200)); G(1010, 340, 110, (110, 100, 60))
    # traffic signal (over the left lane)
    d.rect([4, 360, 16, 632], (44, 44, 54)); d.rect([4, 368, 360, 380], (44, 44, 54))
    d.rect([322, 382, 384, 540], (28, 28, 34), r=12)
    for j, c in enumerate(((255, 60, 60), (255, 190, 60), (60, 230, 120))):
        on = (j == 0 and red) or (j == 2 and not red)
        d.cap(353, 410 + j * 50, 18, c if on else mix(c, (28, 28, 34), 0.8))
        if on: G(353, 410 + j * 50, 120, (170, 30, 30) if j == 0 else (30, 150, 80))
    # cars
    def her(di, p, s):
        if t < STARE[0][0]: mood, tilt = 'laugh', 0.16 * math.sin(t * 8)
        elif t < STARE[1][0]: mood, tilt = 'smile', 0.06 * math.sin(t * 6)
        elif t < PULL: mood, tilt = 'sad', 0.0
        elif t < FSING: mood, tilt = 'flat', -0.3 * ease((t - PULL) / 0.5)
        else: mood, tilt = 'laugh', 0.16 * math.sin(t * 8 + 1)
        S.person(di, p[0], p[1], s, None, 'sit', mood, None, ('long', None), t, 3, 'lap', head_tilt=tilt)
    def ava(di, p, s):
        S.person(di, p[0], p[1], s, GREEN_TOP, 'sit', 'laugh', None, ('bun', None), t, 5, 'lap', head_tilt=0.16 * math.sin(t * 8 + 2.5))
    lit = 1.0 if red else 0.0
    if t >= PULL: car(im, d, G, ava_x(t), SC, YEL, YEL2, ava, t, lit)
    car(im, d, G, HER_X, SC, TEAL, TEAL2, her, t, lit)
    hx = head_x(HER_X); top = BY0 + (326 - 836) * SC
    if t < STARE[0][0]: notes(d, hx - 30, top - 10, t, 4, (255, 236, 160))
    elif t < STARE[1][0]: notes(d, hx - 30, top - 10, t, 2, (220, 220, 200))
    elif t >= FSING:
        notes(d, hx - 30, top - 10, t, 4, (255, 236, 160), seed=1)
        notes(d, head_x(ava_x(t)) - 30, top - 10, t, 4, (150, 240, 180), seed=4)
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))
    x0, y0, w = zoom(t)
    im = im.crop((int(x0 * SS), int(y0 * SS), int((x0 + w) * SS), int((y0 + w) * SS))).resize((PW * SS, PH * SS), Image.LANCZOS)
    db = D(im)
    if BUZZ <= t < PULL:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - PULL + 0.4) / 0.4))
        S.notif(db, im, 220, 36, kk, 'Ava', 'are you the teal car singing at 5th & main??')
    return im.resize((PW, PH), Image.LANCZOS)

def bubble(im, cx, y, text, k, kind='think', target=None):
    if k <= 0: return
    d = ImageDraw.Draw(im); f = MONT(44); lines = text.split('\n')
    tw = max(d.textlength(l, font=f) for l in lines); w, h = tw + 76, 58 * len(lines) + 48
    cx = min(max(cx, w / 2 + 30), W - w / 2 - 30)
    tail = 0.5 if target is None else min(0.85, max(0.15, (target - (cx - w / 2)) / w))
    sc = 0.6 + 0.4 * ease(k / 0.6) + 0.06 * math.sin(min(k, 1) * math.pi)
    lay = Image.new('RGBA', (int(w + 20), int(h + 80)), (0, 0, 0, 0)); L = ImageDraw.Draw(lay)
    if kind == 'think': fill, ol = (255, 255, 255), (232, 96, 120)
    elif kind == 'friend': fill, ol = (150, 222, 170), (30, 60, 40)
    else: fill, ol = (247, 184, 58), (40, 30, 20)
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
    n = nsong(t)
    L = ('SAME SONG ON REPEAT', f'x{n}', (247, 184, 58), pulse([x for x, _ in SONG]), 9, n, (247, 184, 58))
    if t < JOIN[0][0]:
        s = nstare(t); R = ('PEOPLE STARING AT ME', f'x{s}', (240, 80, 80) if s else (150, 150, 160), pulse([x for x, _ in STARE]), 4, s, (240, 80, 80))
    else:
        j = njoin(t); R = ('PEOPLE SINGING WITH ME', f'x{j}', (90, 220, 120), pulse([x for x, _ in JOIN]), 4, j, (70, 190, 110))
    for cx, (lab, val, col, pz, nsq, filled, sqc) in ((290, L), (790, R)):
        f = PIX(30); tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz); tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        x00 = cx - (nsq * 26 - 6) / 2
        for i in range(nsq):
            x = x00 + i * 26; d.rounded_rectangle([x, 352, x + 20, 372], radius=4, fill=sqc if i < filled else (50, 50, 60))
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

BUB = [(0.6, 3.3, 'RED LIGHT. WORSHIP SONG.\nFULL VOLUME.', 'say', 'her'),
       (3.4, 6.1, 'THE BRIDGE IS COMING.\nI WAS BORN FOR THIS.', 'say', 'her'),
       (6.2, 8.7, 'SOMEONE IS STARING.\nKEEP SINGING.', 'think', 'her'),
       (8.8, 11.3, '...WHY IS THIS LIGHT\nSO LONG?', 'think', 'her'),
       (PULL, FSING - 0.1, '...SHE SAW?? WHERE\nIS SHE??', 'think', 'her'),
       (FSING, 17.7, 'SAME SONG!!\nTURN IT UP!!', 'friend', 'ava'),
       (17.8, 19.5, 'ONE MORE TIME!!', 'say', 'her'),
       (19.6, GREEN - 0.1, '...WE\'RE A CHOIR NOW.', 'say', 'her'),
       (GREEN, PUNCH, 'LIGHT\'S GREEN!\nWAFFLES? FOLLOW ME.', 'friend', 'ava')]

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    sc = room(min(T, PUNCH))
    fade = np.clip(np.linspace(14, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    hud(im, T)
    BYB = PY + 20
    for a, b, txt, kind, who in BUB:
        if a <= T < b:
            tx = to_screen(head_x(HER_X) if who == 'her' else head_x(ava_x(T)), min(T, PUNCH))
            bubble(im, 640 if who == 'her' else 380, BYB, txt, T - a, kind, tx)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('SINGING ALONE AT A RED LIGHT?', (245, 245, 245), 0.2), ('3 PEOPLE STARED.', (240, 80, 80), 0.7),
                    ('ONE FRIEND PULLS UP?', (245, 245, 245), 1.6), ('NOW THEY\'RE IN THE CHOIR.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            Lv = ['“Oh magnify Yahweh with me.', 'Let’s exalt his name', 'together.”']
            for i, l in enumerate(Lv):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 820 + i * 86), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PSALM 34:3'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1110), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

SEGS = [('a', 0, BUZZ), ('b', BUZZ, FSING), ('c', FSING, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]
def render(name, a, b):
    tmp = f'{OUT}/{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    from multiprocessing import Pool
    with Pool(len(SEGS)) as pool: pool.starmap(render, SEGS)
    parts = [f'{n}.mp4' for n, _, _ in SEGS if os.path.exists(f'{OUT}/{n}.mp4')]
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
