#!/usr/bin/env python3
"""Snowed in, day 3 (Junko format): cozy living room, a big window full of falling snow, she's on the couch under a
blanket, mugs piling up on the coffee table ("SNOW DAY! SO COZY." -> "DAY 2. STILL COZY. MOSTLY." -> "DAY 3. I HAVE
NAMED THE LAMP." -> "HIS NAME IS GARY. HE'S A GOOD LISTENER."). Tessa: "look out your window!!" -> three friends from
small group outside the window, waving, with a snowman: "COME OUT!! WE BROUGHT SLEDS." -> "...I HAVEN'T WORN SHOES
IN 3 DAYS." -> 4 SECONDS LATER: outside in the snow, snowballs fly -> "WELCOME BACK TO SOCIETY." -> "GARY WHO?"
HUD: DAYS SNOWED IN x1 -> x3 -> OUTSIDE! + EPISODES WATCHED x3 -> x24 -> PAUSED -> SNOWBALLS TO THE FACE x0 -> x3.
Punchline card, verse (Psalm 118:24, WEB). app: notif (Tessa).
usage: python3 snow-day.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, WAVE, OUTS, PUNCH, VERSE, TOTAL = 11.2, 12.3, 17.8, 23.6, 27.4, 31.0
THINK = [(0.5, 'SNOW DAY!\nSO COZY.'), (3.2, 'DAY 2.\nSTILL COZY. MOSTLY.'),
         (5.9, 'DAY 3. I HAVE\nNAMED THE LAMP.'), (8.6, "HIS NAME IS GARY.\nHE'S A GOOD LISTENER.")]
SAYS = [(13.9, 'COME OUT!!\nWE BROUGHT SLEDS.', 'win'), (15.7, "...I HAVEN'T WORN\nSHOES IN 3 DAYS.", 'me'),
        (19.0, 'WELCOME BACK\nTO SOCIETY.', 'f1'), (21.4, 'GARY WHO?', 'me2')]
DAYS = [(0, 1), (3.2, 2), (5.9, 3)]
EPS = [(0, 3), (3.2, 11), (5.9, 19), (8.6, 24)]
HITS = [18.6, 20.0, 21.0]
FL = 720
MX, SY, S0 = 850, 762, 165               # her on the couch
WX, WY, WW, WH = 90, 110, 460, 440       # window
TOPS = [(92, 150, 112), (214, 84, 84), (240, 190, 70)]   # green / red / yellow friends

def day(t): return [v for a, v in DAYS if t >= a][-1]
def eps(t): return [v for a, v in EPS if t >= a][-1]
def hits(t): return sum(1 for h in HITS if t >= h)

def headpos(x, y, s, seed, t, tilt=0.0):   # head of a standing ('walk' pose, not sad) person — mirrors lib.person
    bob = abs(math.sin(t * 6 + seed)) * s * 0.035
    hipy = y - s * 0.95 + bob; neck = (x, hipy - s * 1.05 + math.sin(t * 2.2 + seed) * s * 0.012)
    r = s * 0.34; return neck[0] + tilt * s * 0.4, neck[1] - r * 1.25, r, neck

def beanie(d, hx, hy, r, col):
    d.chord([hx - r * 1.04, hy - r * 1.1, hx + r * 1.04, hy + r * 0.5], 180, 360, col)
    d.rect([hx - r * 1.06, hy - r * 0.34, hx + r * 1.06, hy - r * 0.08], mix(col, (255, 255, 255), 0.45), r=r * 0.12)
    d.cap(hx, hy - r * 1.12, r * 0.26, (250, 250, 250))

def snowfall(d, x0, y0, w, h, t, n, speed, rmax=4):
    for i in range(n):
        sx = x0 + (i * 37.3 + math.sin(t * 0.9 + i) * 10) % w; sy = y0 + (i * 53.7 + t * speed * (0.7 + (i % 5) * 0.12)) % h
        d.cap(sx, sy, 2 + (i % 3) * (rmax - 2) / 2, (246, 248, 255))

def snowman(d, x, y, sc, t):
    for cy, r in ((y - 42 * sc, 44 * sc), (y - 112 * sc, 32 * sc)):
        d.cap(x, cy, r + 2.5, (170, 180, 200)); d.cap(x, cy, r, (250, 252, 255))
    hy = y - 162 * sc; d.cap(x, hy, 24 * sc + 2.5, (170, 180, 200)); d.cap(x, hy, 24 * sc, (250, 252, 255))
    d.poly([(x + 2 * sc, hy - 3 * sc), (x + 2 * sc, hy + 5 * sc), (x + 26 * sc, hy + 2 * sc)], (240, 130, 50))   # carrot
    d.rect([x - 22 * sc, hy - 36 * sc, x + 22 * sc, hy - 18 * sc], (40, 40, 48), r=3); d.rect([x - 15 * sc, hy - 60 * sc, x + 15 * sc, hy - 20 * sc], (40, 40, 48), r=3)
    d.rect([x - 28 * sc, y - 144 * sc, x + 28 * sc, y - 132 * sc], (200, 70, 70), r=5); d.rect([x + 8 * sc, y - 140 * sc, x + 22 * sc, y - 100 * sc], (200, 70, 70), r=5)
    for k in range(3): d.cap(x, y - 120 * sc + k * 16 * sc, 3.5 * sc, (40, 40, 48))
    d.line([(x - 28 * sc, y - 110 * sc), (x - 64 * sc, y - 136 * sc + math.sin(t * 3) * 4)], (110, 80, 56), 5 * sc)
    d.line([(x + 28 * sc, y - 110 * sc), (x + 62 * sc, y - 128 * sc)], (110, 80, 56), 5 * sc)

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - WAVE) / 1.6); dk = day(t)
    im.paste(vgrad(PW * SS, FL * SS, mix((150, 164, 182), (226, 196, 160), warm), mix((122, 134, 156), (198, 164, 128), warm)), (0, 0))
    for xx in range(30, PW, 70): d.line([(xx, 0), (xx, FL)], mix((142, 156, 176), (216, 186, 150), warm), 3)
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((128, 104, 88), (176, 128, 90), warm), mix((84, 66, 56), (120, 84, 58), warm)), (0, FL * SS))
    for i in range(7): d.line([(0, FL + 30 + i * 56), (PW, FL + 30 + i * 56)], mix((112, 90, 76), (158, 114, 80), warm), 3)
    d.rect([0, FL - 10, PW, FL + 6], (236, 232, 224))
    # ---- outdoors (drawn full-size, shown through the window) ----
    od = Image.new('RGB', (PW * SS, PH * SS)); o = D(od)
    od.paste(vgrad(PW * SS, int(WH * SS), (176, 188, 208), (226, 230, 238)), (0, int(WY * SS)))
    for i, (tx, th) in enumerate([(120, 120), (200, 160), (300, 110), (390, 150), (480, 130), (560, 170)]):
        o.poly([(tx, WY + 300 - th), (tx - 40, WY + 320), (tx + 40, WY + 320)], (120, 140, 140))
        o.poly([(tx, WY + 296 - th), (tx - 22, WY + 300 - th * 0.45), (tx + 22, WY + 300 - th * 0.45)], (236, 240, 246))
    drift = 70 + 45 * min(1, t / 6.5)
    gy = WY + WH - drift
    for fx in range(110, 560, 70):   # fence posts slowly buried
        o.rect([fx, gy - 60 + drift * 0.6 - 20, fx + 14, WY + WH], (150, 120, 96), r=3); o.cap(fx + 7, gy - 60 + drift * 0.6 - 20, 9, (246, 248, 252))
    o.rect([90, gy - 30 + drift * 0.6, 560, gy - 22 + drift * 0.6], (150, 120, 96))
    o.rect([WX, gy, WX + WW, WY + WH], (240, 244, 250))
    for mx_ in range(WX, WX + WW + 60, 90): o.cap(mx_, gy + 4, 40, (240, 244, 250))
    if t >= WAVE:
        ks = ease((t - WAVE) / 0.5)
        snowman(o, 480, WY + WH - 14, 0.62 * (0.4 + 0.6 * ks), t)
        for i, (fx0, fx1, col, hair) in enumerate([(-60, 170, TOPS[0], 'bun'), (-60, 290, TOPS[1], 'long'), (620, 395, TOPS[2], 'bob')]):
            kf = ease((t - WAVE - 0.15 * i) / 0.7); fx = lerp(fx0, fx1, kf)
            moving = kf < 1
            tt = t if moving else 0.0
            hd = S.person(o, fx, WY + WH - 12, 92, col, 'walk', 'laugh', None, (hair, None), tt, 4 + i, 'umbrella')
            hx, hy, r, _ = headpos(fx, WY + WH - 12, 92, 4 + i, tt)
            beanie(o, hx, hy, r, mix(col, (40, 40, 50), 0.3))
            if hd: o.cap(hd[0] + math.sin(t * 10 + i * 2) * 7, hd[1] - 6, 11, mix(col, (40, 40, 50), 0.3))   # waving mitten
    snowfall(o, WX, WY, WW, WH, t, 46, 60)
    box = [int(v * SS) for v in (WX, WY, WX + WW, WY + WH)]
    im.paste(od.crop(box), box[:2])
    d.rect([WX, WY, WX + WW, WY + WH], None, r=6, outline=(246, 242, 236), width=12)
    d.line([(WX + WW / 2, WY), (WX + WW / 2, WY + WH)], (246, 242, 236), 8); d.line([(WX, WY + WH * 0.5), (WX + WW, WY + WH * 0.5)], (246, 242, 236), 8)
    d.rect([WX - 20, WY + WH, WX + WW + 20, WY + WH + 18], (236, 230, 220), r=4)   # sill
    d.rect([WX - 14, WY + WH - 14, WX + WW + 14, WY + WH], (250, 252, 255), r=6)   # snow on the outside sill
    d.rect([WX - 30, 90, WX + WW + 30, 104], (180, 160, 140), r=6)
    d.rect([WX - 46, 96, WX - 4, 590], mix((110, 130, 170), (200, 110, 90), warm), r=14)
    d.rect([WX + WW + 4, 96, WX + WW + 46, 590], mix((110, 130, 170), (200, 110, 90), warm), r=14)
    # wall frames above the couch
    S.frames_on_wall(d, [(720, 170, 120, 150, (110, 84, 64), (150, 176, 200)), (870, 210, 100, 100, (110, 84, 64), (220, 170, 130))])
    # floor lamp "Gary"
    gary = 1 + 0.08 * math.sin(t * 2) if 5.9 <= t < 11.1 else 1
    d.ell([570, 752, 650, 772], (70, 60, 54)); d.rect([606, 420, 614, 762], (70, 60, 54))
    d.poly([(560 - 4 * gary, 430), (660 + 4 * gary, 430), (636, 360), (584, 360)], (250, 222, 160))
    G(610, 420, 170 * gary, (150, 110, 50))
    # couch
    cc = mix((90, 110, 150), (110, 120, 160), warm)
    d.rect([680, 560, 1070, 770], mix(cc, (0, 0, 0), 0.12), r=36)
    d.rect([690, 720, 1060, 820], cc, r=20)
    d.rect([660, 640, 730, 830], mix(cc, (255, 255, 255), 0.08), r=26); d.rect([1020, 640, 1080, 830], mix(cc, (255, 255, 255), 0.08), r=26)
    d.rect([700, 820, 716, 860], (70, 56, 48)); d.rect([1030, 820, 1046, 860], (70, 56, 48))
    d.rect([940, 600, 1030, 690], (240, 190, 90), r=18)   # cushion
    # rug + coffee table with the mugs of the week
    d.ell([300, 880, 1060, 1060], mix((150, 120, 140), (200, 130, 110), warm)); d.ell([340, 900, 1020, 1040], None, outline=mix((180, 150, 170), (230, 170, 140), warm), width=6)
    d.rect([380, 860, 700, 884], (120, 86, 60), r=6); d.rect([396, 884, 412, 960], (100, 72, 50)); d.rect([668, 884, 684, 960], (100, 72, 50))
    nm = 1 + (dk - 1) * 2 if t < OUTS else 5
    for i in range(nm):
        mx_ = 410 + i * 46; mc = [(230, 120, 110), (120, 170, 220), (240, 210, 120), (150, 200, 150), (230, 230, 226)][i % 5]
        d.rect([mx_, 816, mx_ + 34, 860], mc, r=6); d.arc([mx_ + 26, 824, mx_ + 46, 848], -90, 90, mc, 5)
    d.rect([610, 846, 690, 858], (40, 40, 48), r=5)   # remote
    # her: sad-ish on the couch -> phone -> looks out the window
    holding = t >= BUZZ + 0.9
    if t < BUZZ: mood, tilt = ('flat' if t >= 3.2 else 'smile'), (0.1 + 0.04 * math.sin(t * 1.3)) if t >= 5.9 else 0.0
    elif t < WAVE + 0.6: mood, tilt = 'flat', -0.05
    elif t < 15.7: mood, tilt = 'smile', -0.18
    else: mood, tilt = 'flat', 0.06
    hand = S.person(d, MX, SY, S0, None, 'sit', mood, None, ('bob', None), t, 1, 'phone' if holding else 'lap', head_tilt=tilt)
    # blanket over her lap
    bc1, bc2 = (196, 90, 90), (236, 200, 120)
    d.rect([MX - 70, SY - 34, MX + 150, SY + 96], bc1, r=30)
    for k in range(4): d.line([(MX - 54 + k * 54, SY - 30), (MX - 54 + k * 54, SY + 92)], bc2, 6)
    for k in range(2): d.line([(MX - 66, SY + 8 + k * 44), (MX + 146, SY + 8 + k * 44)], bc2, 6)
    if holding:
        d.rect([hand[0] - 28, hand[1] - 46, hand[0] + 28, hand[1] + 36], (40, 40, 50), r=9); d.rect([hand[0] - 22, hand[1] - 40, hand[0] + 22, hand[1] + 30], (150, 190, 240), r=6); G(hand[0], hand[1], 60, (25, 40, 70))
    else:
        buzz = BUZZ <= t < BUZZ + 1.0; jit = math.sin(t * 90) * 3 if buzz else 0
        d.rect([MX + 92 + jit, SY - 46, MX + 140 + jit, SY - 34], (230, 240, 255) if buzz else (40, 40, 50), r=4)
        if buzz: G(MX + 116, SY - 40, 60, (80, 110, 180))
    # TV flicker on her (TV is off-screen, in front)
    if t < BUZZ + 0.5:
        fl = 0.7 + 0.3 * math.sin(t * 7) * math.sin(t * 3.1)
        G(MX - 20, SY - 120, 190, tuple(int(v * fl) for v in (20, 40, 80)))
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.3) / 0.4))
        big = im.resize((PW * SS, PH * SS)); S.notif(D(big), big, 220, 50, kk, 'Tessa', 'look out your window!!')
        im = big.resize((PW, PH), Image.LANCZOS)
    return im

ME2, F1, F2, F3 = (300, 930, 172), (760, 930, 160), (940, 940, 150), (110, 950, 150)
THROWERS = [F1, F2, F1]

def outside(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    GY = 640
    im.paste(vgrad(PW * SS, GY * SS, (150, 186, 228), (236, 230, 226)), (0, 0))
    d.cap(860, 170, 60, (255, 244, 210)); G(860, 170, 160, (90, 80, 50))
    for i, (hx, hr) in enumerate([(160, 260), (560, 300), (980, 240)]): d.cap(hx, GY + 120, hr, (226, 232, 244))
    # her house (left) — door open, warm light
    d.rect([0, 300, 330, GY + 20], (186, 120, 100)); d.poly([(-30, 310), (165, 190), (360, 310)], (110, 74, 66))
    d.poly([(-30, 310), (165, 190), (360, 310), (360, 296), (165, 176), (-30, 296)], (250, 252, 255))
    d.rect([40, 380, 130, 470], (255, 220, 150)); d.rect([40, 380, 130, 470], None, outline=(240, 236, 228), width=8); G(85, 425, 50, (60, 44, 16))
    d.rect([200, 420, 290, GY + 20], (255, 214, 140)); d.rect([270, 420, 300, GY + 20], (110, 74, 66)); G(220, 560, 50, (70, 50, 20))
    for tx, th in ((470, 220), (620, 260), (1010, 230)):
        d.poly([(tx, GY - th), (tx - 70, GY + 10), (tx + 70, GY + 10)], (70, 120, 100))
        for k in range(3): d.poly([(tx, GY - th + k * th * 0.3), (tx - 26 - k * 14, GY - th * 0.62 + k * th * 0.3), (tx + 26 + k * 14, GY - th * 0.62 + k * th * 0.3)], (244, 248, 252))
    im.paste(vgrad(PW * SS, (PH - GY) * SS, (246, 248, 252), (206, 216, 232)), (0, GY * SS))
    for k in range(5): d.arc([-200 + k * 300, GY + 40 + (k % 2) * 60, 200 + k * 300, GY + 200 + (k % 2) * 60], 200, 340, (220, 228, 240), 5)
    # footprints from the door to her
    for i in range(7): d.ell([250 + i * 8 + (i % 2) * 16, GY + 30 + i * 34, 266 + i * 8 + (i % 2) * 16, GY + 42 + i * 34], (200, 210, 226))
    # sled + snowman
    d.rect([400, 890, 520, 914], (210, 70, 70), r=10); d.arc([502, 880, 542, 914], -90, 30, (210, 70, 70), 7)
    snowman(d, 580, 905, 1.25, t)
    # friends
    n = hits(t); tt = t
    for i, ((fx, fy, fs), col, hair) in enumerate(zip((F1, F2, F3), TOPS, ('bun', 'long', 'bob'))):
        throwing = any(h - 0.85 <= t < h - 0.45 for h, th in zip(HITS, THROWERS) if th == (fx, fy, fs))
        arm = 'umbrella' if throwing or i == 2 else 'lap'
        hd = S.person(d, fx, fy, fs, col, 'walk', 'laugh' if n else 'smile', None, (hair, None), 0.0, 4 + i, arm)
        hx, hy, r, _ = headpos(fx, fy, fs, 4 + i, 0.0); beanie(d, hx, hy, r, mix(col, (40, 40, 50), 0.3))
        if hd: d.cap(hd[0] + (math.sin(t * 10 + i) * 7 if i == 2 else 0), hd[1] - 6, 13, mix(col, (40, 40, 50), 0.3))
    # her (cream, with a borrowed red scarf + beanie)
    mood = 'laugh' if n else 'smile'
    tilt = 0.08 * math.sin(t * 12) if n and t < HITS[0] + 0.6 or (n >= 2 and t < HITS[-1] + 0.8) else 0.0
    sx, sy, ss = ME2
    S.person(d, sx, sy, ss, None, 'walk', mood, None, ('bob', None), 0.0, 1, 'lap', head_tilt=tilt)
    hx, hy, r, neck = headpos(sx, sy, ss, 1, 0.0, tilt)
    d.rect([neck[0] - 40, neck[1] - 6, neck[0] + 40, neck[1] + 20], (200, 60, 70), r=10); d.rect([neck[0] + 14, neck[1] + 6, neck[0] + 38, neck[1] + 70], (200, 60, 70), r=8)
    beanie(d, hx, hy, r, (120, 90, 170))
    # snowballs: arc from thrower to her, splat stays
    for h, (fx, fy, fs) in zip(HITS, THROWERS):
        k = (t - (h - 0.6)) / 0.6
        tx, ty = hx + (h * 37 % 30) - 15, hy + (h * 53 % 40) - 10
        if 0 <= k < 1:
            bx = lerp(fx - fs * 0.3, tx, k); by = lerp(fy - fs * 2.0, ty, k) - math.sin(k * math.pi) * 120
            d.cap(bx, by, 15, (160, 170, 190)); d.cap(bx, by, 13, (252, 252, 255))
        elif k >= 1:
            ka = min(1, (k - 1) * 0.6 / 0.15)
            for j in range(6):
                a = j * 1.05 + h; rr = 22 * ka
                d.cap(tx + math.cos(a) * rr, ty + math.sin(a) * rr * 0.6, 8, (252, 252, 255))
            d.cap(tx, ty, 14, (252, 252, 255))
    snowfall(d, 0, 0, PW, PH, t, 40, 50, 3)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if OUTS <= t < OUTS + 1.5:
        a = ease((t - OUTS) / 0.2) * (1 - ease((t - OUTS - 1.2) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = '4 SECONDS LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 26, x0 + tw + 26, 92], radius=30, fill=mix((190, 210, 236), (14, 14, 20), a))
        dd.text((x0, 36), s, font=f, fill=mix((190, 210, 236), (250, 250, 250), a))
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
    out = t >= OUTS
    dk = day(t)
    if out: Lh = ('DAYS SNOWED IN', 'OUTSIDE!', (90, 220, 120), pulse([OUTS]), [(90, 220, 120)] * 3, 3)
    else:
        col = (247, 184, 58) if dk == 1 else (240, 80, 80)
        Lh = ('DAYS SNOWED IN', f'x{dk}', col, pulse([a for a, _ in DAYS[1:]]), [col if i < dk else (50, 50, 60) for i in range(3)], 3)
    if out:
        n = hits(t); col = (90, 220, 120) if n else (150, 150, 160)
        R = ('SNOWBALLS TO THE FACE', f'x{n}', col, pulse(HITS), [col if i < n else (50, 50, 60) for i in range(3)], 3)
    else:
        e = eps(t)
        if t >= BUZZ + 0.5: R = ('EPISODES WATCHED', 'PAUSED', (247, 184, 58), pulse([BUZZ + 0.5]), [(247, 184, 58)] * 8, 8)
        else:
            col = (247, 184, 58) if e < 10 else (240, 80, 80)
            R = ('EPISODES WATCHED', f'x{e}', col, pulse([a for a, _ in EPS[1:]]), [col if i < round(e / 24 * 8) else (50, 50, 60) for i in range(8)], 8)
    for cx, (lab, val, col, pz, sq, nsq) in ((290, Lh), (790, R)):
        f = PIX(30)
        while d.textlength(lab, font=f) > 470: f = PIX(f.size - 1)
        tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz)
        while d.textlength(val, font=f) > 480: f = MONT(f.size - 2)
        tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        x0 = cx - (nsq * 26 - 6) / 2
        for i in range(nsq):
            x = x0 + i * 26; d.rounded_rectangle([x, 352, x + 20, 372], radius=4, fill=sq[i])
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    tt = min(T, PUNCH)
    sc = room(tt) if tt < OUTS else outside(tt)
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    hud(im, T)
    BY = PY + 150
    for j, (t0, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else BUZZ - 0.1
        if t0 <= T < end: bubble(im, MX - 40, BY + 40, txt, T - t0, 'think', MX + 20)
    for j, (t0, txt, who) in enumerate(SAYS):
        end = {0: 15.6, 1: OUTS - 0.1, 2: 21.3, 3: PUNCH - 0.2}[j]
        if not (t0 <= T < end): continue
        if who == 'win': bubble(im, 330, PY + 30, txt, T - t0, 'co', 300)
        elif who == 'me': bubble(im, MX - 60, BY + 40, txt, T - t0, 'say', MX + 20)
        elif who == 'f1': bubble(im, F1[0], PY + 230, txt, T - t0, 'co', F1[0])
        else: bubble(im, ME2[0] + 40, PY + 210, txt, T - t0, 'say', ME2[0])
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('SNOWED IN, ALONE?', (245, 245, 245), 0.2), ('24 EPISODES. BEST FRIEND: A LAMP.', (240, 80, 80), 0.7),
                    ('FRIENDS AT THE WINDOW?', (245, 245, 245), 1.6), ('BOOTS ON IN 4 SECONDS.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“This is the day', 'that Yahweh has made.', 'We will rejoice', 'and be glad in it!”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 740 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PSALM 118:24'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1120), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, BUZZ), ('b', BUZZ, OUTS), ('c', OUTS, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
