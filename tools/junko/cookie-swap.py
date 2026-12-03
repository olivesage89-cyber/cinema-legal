#!/usr/bin/env python3
"""Christmas cookies, alone (Junko format): her kitchen at night, snow in the window, oven glowing, smoke alarm on the
ceiling. "CHRISTMAS COOKIES. HOW HARD CAN IT BE?" -> she pulls out batch 1: charcoal -> "BATCH 2: THE SMOKE ALARM
KNOWS MY NAME." -> "WHO AM I EVEN BAKING FOR?" Jess: "cookie swap at mine tonight!! bring anything" ->
"...DOES CHARCOAL COUNT AS 'ANYTHING'?" -> 20 MINUTES LATER: friends' table under string lights, every plate is burnt:
"WE ALL BURNED OURS." -> "THIS ONE'S A SNOWMAN. ALLEGEDLY." -> "BEST COOKIE SWAP EVER."
HUD: BATCHES BURNT x0 -> x3 -> (ALL OF US) x11 + SMOKE ALARM x0 -> x2 -> FRIENDS AT THE TABLE x4.
Punchline card, verse (Psalm 34:8, WEB). app: notif (Jess).
usage: python3 cookie-swap.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, OUTS, PUNCH, VERSE, TOTAL = 11.2, 16.8, 24.4, 28.2, 31.8
THINK = [(0.5, 'CHRISTMAS COOKIES.\nHOW HARD CAN IT BE?'), (3.2, 'BATCH 1:\nCHARCOAL.'),
         (5.9, 'BATCH 2: THE SMOKE\nALARM KNOWS MY NAME.'), (8.6, 'WHO AM I EVEN\nBAKING FOR?')]
SAYS = [(14.2, "...DOES CHARCOAL\nCOUNT AS \"ANYTHING\"?", 'me'),
        (18.2, 'WE ALL\nBURNED OURS.', 'f1'), (20.2, "THIS ONE'S A SNOWMAN.\nALLEGEDLY.", 'f3'), (22.3, 'BEST COOKIE\nSWAP EVER.', 'me2')]
BATCH = [(3.2, 1), (5.9, 2), (8.6, 3)]
ALARM = [5.9, 8.6]
ALL = [(OUTS, 3), (18.2, 7), (20.2, 11)]
ARRIVE = [OUTS + 0.25, OUTS + 0.55, OUTS + 0.85]
FL = 760
MX, MY, MS = 400, 1010, 178            # her, standing in the kitchen
TOPS = [(92, 150, 112), (150, 110, 200), (240, 190, 70)]   # green / purple / yellow friends

def batch(t): return ([0] + [v for a, v in BATCH if t >= a])[-1]
def alarms(t): return sum(1 for a in ALARM if t >= a)
def allb(t): return [v for a, v in ALL if t >= a][-1]

def neckpos(x, y, s, seed, t, sad):      # mirrors lib.person ('walk' pose)
    bob = abs(math.sin(t * 6 + seed)) * s * 0.035
    hipy = y - s * 0.95 + bob
    return (x + (s * 0.06 if sad else 0), hipy - s * 1.05 + (s * 0.16 if sad else 0) + math.sin(t * 2.2 + seed) * s * 0.012), hipy

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def cookie(d, x, y, r, burnt=1.0, seed=0):
    c = mix((214, 160, 96), (46, 36, 32), burnt)
    d.cap(x, y, r + 2, mix(c, (0, 0, 0), 0.4)); d.cap(x, y, r, c)
    for k in range(3):
        a = seed * 1.7 + k * 2.1; d.cap(x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45, r * 0.13, mix(c, (0, 0, 0), 0.5))

def smoke(d, x, y, t, t0, n=7, spread=1.0):
    if t < t0: return
    a = t - t0
    for i in range(n):
        ph = (a * 0.5 + i / n) % 1.0
        life = max(0, 1 - a / 4.5) if a > 2.5 else 1
        if a < (i / n) * 2: continue
        px = x + math.sin(i * 2.3 + a * 1.4) * 40 * spread * ph + (i % 3 - 1) * 20
        py = y - ph * 300
        r = 24 + ph * 50
        g = int(lerp(120, 200, ph))
        k = (1 - ph) * life
        if k > 0.05: d.cap(px, py, r, mix((92, 80, 74), (g, g, g + 6), 0.4 + 0.6 * (1 - k)))

def kitchen(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    haze = min(1, batch(t) / 3 * 0.8)
    im.paste(vgrad(PW * SS, FL * SS, mix((92, 108, 120), (118, 118, 122), haze), mix((70, 84, 98), (96, 96, 100), haze)), (0, 0))
    # tile backsplash
    for yy in range(430, 560, 34):
        for xx in range(0, PW, 60): d.rect([xx + (17 if (yy // 34) % 2 else 0) - 2, yy, xx + 56 + (17 if (yy // 34) % 2 else 0) - 2, yy + 30], mix((210, 222, 222), (170, 176, 178), haze), r=4)
    im.paste(vgrad(PW * SS, (PH - FL) * SS, (122, 96, 84), (80, 62, 54)), (0, FL * SS))
    for i in range(6):
        for j in range(12): d.rect([j * 92 + (46 if i % 2 else 0), FL + 8 + i * 54, j * 92 + 88 + (46 if i % 2 else 0), FL + 58 + i * 54], (112 - i * 3, 88 - i * 2, 78 - i * 2), r=3)
    # window (night, snow) top-left
    S.window(d, 50, 110, 260, 250, (236, 232, 224), (18, 22, 46), (52, 62, 104), t, panel=im)
    for i in range(22):
        sx = 60 + (i * 47.3 + math.sin(t + i) * 8) % 240; sy = 120 + (i * 31.7 + t * 40) % 230
        d.cap(sx, sy, 2.5, (240, 244, 255))
    d.rect([40, 360, 320, 376], (236, 232, 224), r=4)
    S.plant(d, 110, 360, (200, 110, 90), (90, 150, 90), t)
    d.rect([180, 330, 220, 360], (240, 236, 228), r=6); d.rect([186, 318, 214, 332], (200, 70, 70), r=4)   # jar
    # upper cabinets
    for cx in (370, 540, 870):
        d.rect([cx, 70, cx + 150, 330], (236, 226, 206), r=8); d.rect([cx + 14, 84, cx + 136, 316], (226, 214, 192), r=6)
        d.rect([cx + 118, 190, cx + 126, 230], (150, 130, 110), r=3)
    # range hood above the oven
    d.poly([(700, 250), (860, 250), (900, 360), (660, 360)], (190, 196, 200)); d.rect([750, 70, 810, 252], (180, 186, 190))
    # smoke alarm on the ceiling (top right)
    blink = any(a <= t < a + 1.8 for a in ALARM) and math.sin(t * 22) > 0
    d.rect([990, 0, 1004, 30], (220, 220, 220)); d.ell([952, 26, 1042, 60], (240, 240, 236), outline=(170, 170, 170), width=3)
    d.cap(997, 46, 7, (255, 60, 60) if blink else (110, 40, 40))
    if blink:
        G(997, 46, 70, (180, 30, 30))
        dd = d; f = MONT(34 * SS)
        for k, (ox, oy) in enumerate(((-120, 70), (-40, 98))):
            dd.text((997 + ox, 46 + oy), 'BEEP!', f, (255, 90, 90))
    # counter
    d.rect([0, 560, PW, 590], (240, 236, 228), r=4); d.rect([0, 590, PW, FL], (150, 112, 86))
    for cx in (20, 230, 440, 920):
        d.rect([cx, 610, cx + 190, FL - 20], (164, 124, 96), r=8); d.rect([cx + 80, 630, cx + 110, 640], (220, 210, 190), r=4)
    d.rect([0, FL - 10, PW, FL], (90, 66, 52))
    # oven
    ox0, ox1 = 660, 900
    d.rect([ox0, 540, ox1, FL - 6], (70, 74, 82), r=10); d.rect([ox0, 540, ox1, 590], (50, 52, 58), r=8)
    for k in range(4): d.cap(ox0 + 40 + k * 54, 565, 11, (200, 200, 206))
    hot = 0.6 + 0.4 * math.sin(t * 3) if t < BUZZ else 0.4
    d.rect([ox0 + 26, 610, ox1 - 26, 720], mix((60, 40, 30), (255, 150, 60), hot * 0.8), r=10)
    d.rect([ox0 + 26, 610, ox1 - 26, 720], None, r=10, outline=(40, 40, 46), width=6)
    d.rect([ox0 + 30, 598, ox1 - 30, 606], (200, 200, 206), r=3)
    G(780, 665, 90, tuple(int(v * hot) for v in (120, 60, 20)))
    # trays of burnt batches on the counter (left)
    nb = batch(t)
    for b in range(min(nb, 2) if t < BUZZ else 3):
        tx = 250 + b * 30; ty = 548 - b * 12
        d.rect([tx - 6, ty - 4, tx + 230, ty + 12], (170, 172, 178), r=4)
        for j in range(5): cookie(d, tx + 22 + j * 44, ty - 8, 16, 1.0, j + b)
    # mixing bowl + flour bag
    d.chord([500, 500, 620, 600], 0, 180, (120, 170, 210)); d.rect([496, 546, 624, 552], (100, 150, 190))
    d.rect([920, 470, 990, 560], (240, 236, 226), r=6); d.text((930, 500), 'FLOUR', INTER('700', 16 * SS), (150, 140, 120))
    # smoke bursts from the oven for each batch
    for a, _ in BATCH: smoke(d, 780, 600, t, a - 0.4)
    # her
    nb = batch(t)
    sad = t >= 3.2
    if t < 3.2: mood, arm, tilt = 'smile', 'lap', 0.0
    elif t < BUZZ: mood, arm, tilt = ('flat' if t < 8.6 else 'sad'), 'phone', (0.04 * math.sin(t * 1.3) + (0.12 if t >= 8.6 else 0.0))
    elif t < BUZZ + 0.9: mood, arm, tilt = 'flat', 'lap', -0.04
    elif t < 14.2: mood, arm, tilt = 'smile', 'phone', -0.1
    else: mood, arm, tilt = 'flat', 'phone', 0.08
    sad = mood in ('sad', 'flat')
    hand = S.person(d, MX, MY, MS, None, 'walk', mood, None, ('bun', None), 0.0, 1, arm, head_tilt=tilt)
    neck, hipy = neckpos(MX, MY, MS, 1, 0.0, sad)
    # apron (bib + skirt) with a little heart
    AP = (214, 84, 84)
    d.rect([neck[0] - MS * 0.13, neck[1] + MS * 0.16, neck[0] + MS * 0.13, neck[1] + MS * 0.46], AP, r=10)
    d.line([(neck[0] - MS * 0.1, neck[1] + MS * 0.18), (neck[0] - MS * 0.06, neck[1] - MS * 0.02)], AP, 7); d.line([(neck[0] + MS * 0.1, neck[1] + MS * 0.18), (neck[0] + MS * 0.06, neck[1] - MS * 0.02)], AP, 7)
    d.rect([MX - MS * 0.24, hipy - MS * 0.28, MX + MS * 0.24, hipy + MS * 0.34], AP, r=14)
    d.rect([MX - MS * 0.26, hipy - MS * 0.32, MX + MS * 0.26, hipy - MS * 0.24], (250, 240, 236), r=5)
    d.cap(neck[0] - 7, neck[1] + MS * 0.28, 8, (250, 240, 236)); d.cap(neck[0] + 7, neck[1] + MS * 0.28, 8, (250, 240, 236)); d.poly([(neck[0] - 15, neck[1] + MS * 0.3), (neck[0] + 15, neck[1] + MS * 0.3), (neck[0], neck[1] + MS * 0.38)], (250, 240, 236))
    # flour smudge on her head
    hx = neck[0] + tilt * MS * 0.4 + (MS * 0.08 if sad else 0); hy = neck[1] - MS * 0.34 * (0.55 if sad else 1.25)
    d.cap(hx + 22, hy + 6, 9, (255, 255, 255)); d.cap(hx + 32, hy + 14, 6, (255, 255, 255))
    if hand and t < BUZZ:
        # holding the fresh burnt tray with oven mitts
        hx2, hy2 = hand
        d.rect([hx2 - 120, hy2 - 6, hx2 + 120, hy2 + 8], (170, 172, 178), r=4)
        for j in range(5): cookie(d, hx2 - 88 + j * 44, hy2 - 12, 17, 1.0, j + nb)
        for sx in (-1, 1): d.rect([hx2 + sx * 70 - 22, hy2 - 10, hx2 + sx * 70 + 22, hy2 + 30], (120, 170, 120), r=12)
        if t - BATCH[min(nb, 3) - 1][0] < 2.2:
            for k in range(3):
                ph = ((t * 0.8) + k / 3) % 1
                d.line([(hx2 - 50 + k * 50 + math.sin(t * 4 + k) * 6, hy2 - 30 - ph * 70), (hx2 - 50 + k * 50 + math.sin(t * 4 + k + 1) * 6, hy2 - 60 - ph * 70)], (150, 150, 150), 5)
    elif hand:
        d.rect([hand[0] - 28, hand[1] - 46, hand[0] + 28, hand[1] + 36], (40, 40, 50), r=9); d.rect([hand[0] - 22, hand[1] - 40, hand[0] + 22, hand[1] + 30], (150, 190, 240), r=6); G(hand[0], hand[1], 60, (25, 40, 70))
    if BUZZ <= t < BUZZ + 0.9:   # phone buzzing on the counter
        jit = math.sin(t * 90) * 3
        d.rect([560 + jit, 540, 610 + jit, 556], (230, 240, 255), r=4); G(585, 548, 60, (80, 110, 180))
    # haze over everything
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if haze > 0:
        a = np.asarray(im, np.float32); hz = haze * 0.12 * (0.8 + 0.2 * math.sin(t * 1.5))
        im = Image.fromarray(np.clip(a * (1 - hz) + 200 * hz, 0, 255).astype(np.uint8))
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.4) / 0.4))
        big = im.resize((PW * SS, PH * SS)); S.notif(D(big), big, 220, 50, kk, 'Jess', 'cookie swap tonight!! bring anything')
        im = big.resize((PW, PH), Image.LANCZOS)
    return im

ME2 = (220, 1010, 180)
FR = [(465, 1010, 170), (700, 1010, 175), (925, 1010, 168)]

def swap(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    class GL:
        @staticmethod
        def cap(x, y, r, c): G(x, y, r, c)
    FL2 = 700
    im.paste(vgrad(PW * SS, FL2 * SS, (196, 132, 104), (160, 104, 84)), (0, 0))
    for xx in range(40, PW, 80): d.line([(xx, 0), (xx, FL2)], (186, 124, 98), 3)
    im.paste(vgrad(PW * SS, (PH - FL2) * SS, (120, 80, 60), (84, 56, 44)), (0, FL2 * SS))
    d.rect([0, FL2 - 8, PW, FL2 + 4], (240, 230, 214))
    S.string_lights(d, GL, 0, PW, 40, t)
    S.window(d, 820, 120, 200, 230, (240, 230, 214), (20, 24, 52), (60, 64, 110), t, panel=im)
    # wreath + frames
    for k in range(14):
        a = k / 14 * math.pi * 2; d.cap(120 + math.cos(a) * 60, 230 + math.sin(a) * 60, 22, (60, 120, 80) if k % 2 else (80, 140, 96))
    d.cap(120, 290, 12, (210, 60, 60)); d.poly([(100, 300), (120, 290), (110, 330)], (210, 60, 60)); d.poly([(140, 300), (120, 290), (130, 330)], (210, 60, 60))
    S.frames_on_wall(d, [(320, 150, 110, 140, (110, 74, 56), (230, 190, 150)), (460, 190, 90, 90, (110, 74, 56), (150, 180, 200))])
    # little tree in the corner
    d.rect([640, 540, 660, FL2], (110, 74, 50))
    for k in range(3): d.poly([(650, 300 + k * 80), (570 - k * 20, 430 + k * 80), (730 + k * 20, 430 + k * 80)], (60, 120, 90))
    for k in range(8): d.cap(600 + (k * 37) % 110, 380 + (k * 53) % 180, 8, [(255, 210, 90), (230, 80, 80), (140, 190, 240)][k % 3]); G(600 + (k * 37) % 110, 380 + (k * 53) % 180, 26, (100, 80, 40))
    d.poly([(650, 280), (642, 304), (662, 296), (638, 296), (658, 304)], (255, 220, 100))
    # people standing behind the table
    n_here = sum(1 for a in ARRIVE if t >= a); snowhand = None
    laugh = t >= 18.2
    for i, ((fx, fy, fs), col, hair) in enumerate(zip(FR, TOPS, ('bun', 'long', 'bob'))):
        k = ease((t - ARRIVE[i] + 0.25) / 0.5)
        if k <= 0: continue
        x = lerp(PW + 120, fx, k)
        hd = S.person(d, x, fy, fs, col, 'walk', 'laugh' if laugh else 'smile', None, (hair, None), 0.0 if k >= 1 else t, 4 + i,
                 'umbrella' if (i == 2 and t >= 20.2) else ('pray' if i == 1 and 20.2 <= t < 22.3 else 'lap'),
                 head_tilt=(0.08 * math.sin(t * 11 + i) if laugh and (20.6 < t < 21.8 or 18.6 < t < 19.4) else 0.0))
        if i == 2 and hd is not None: snowhand = hd
    mood = 'laugh' if t >= 18.6 else 'smile'
    tilt = 0.08 * math.sin(t * 12) if (18.6 < t < 19.4 or 20.6 < t < 21.8) else 0.0
    S.person(d, ME2[0], ME2[1], ME2[2], None, 'walk', mood, None, ('bun', None), 0.0, 1, 'lap', head_tilt=tilt)
    neck, hipy = neckpos(ME2[0], ME2[1], ME2[2], 1, 0.0, False)
    d.rect([neck[0] - ME2[2] * 0.13, neck[1] + ME2[2] * 0.16, neck[0] + ME2[2] * 0.13, neck[1] + ME2[2] * 0.46], (214, 84, 84), r=10)
    d.line([(neck[0] - ME2[2] * 0.1, neck[1] + ME2[2] * 0.18), (neck[0] - ME2[2] * 0.06, neck[1] - ME2[2] * 0.02)], (214, 84, 84), 7); d.line([(neck[0] + ME2[2] * 0.1, neck[1] + ME2[2] * 0.18), (neck[0] + ME2[2] * 0.06, neck[1] - ME2[2] * 0.02)], (214, 84, 84), 7)
    # table in front
    d.rect([40, 790, 1040, 830], (250, 246, 238), r=10)
    for k in range(10): d.rect([40 + k * 100, 790, 90 + k * 100, 830], (210, 70, 70) if k % 2 else (250, 246, 238))
    d.rect([40, 830, 1040, 1000], (234, 226, 214));
    for k in range(10): d.line([(90 + k * 100, 830), (90 + k * 100, 1000)], (220, 206, 190), 3)
    # plates of burnt cookies (more appear as friends arrive)
    plates = [(170, 0), (370, 1), (590, 2), (820, 3)]
    for pi, (px, who) in enumerate(plates):
        if who > n_here: continue
        d.ell([px - 90, 752, px + 90, 806], (248, 248, 250), outline=(200, 200, 210), width=3)
        for j, (dx, dy) in enumerate(((-40, 772), (0, 768), (40, 774), (-18, 754), (22, 752))):
            cookie(d, px + dx, dy, 18, 0.75 + 0.25 * ((j + pi) % 2), j + pi * 3)
    # the "snowman" cookie, held up high by the yellow friend
    if snowhand is not None:
        sx, sy = snowhand[0] + 58, snowhand[1] + 18 - math.sin(min(1, (t - 20.2) / 0.4) * math.pi) * 14
        for (dx, dy, r) in ((0, 14, 36), (8, -34, 24), (-30, -4, 13), (36, -10, 11)): d.cap(sx + dx, sy + dy, r + 2, (30, 24, 22)); d.cap(sx + dx, sy + dy, r, (66, 50, 42))
        for (dx, dy) in ((2, -38), (16, -38)): d.cap(sx + dx, sy + dy, 4, (250, 250, 250))
        for k in range(3): d.cap(sx + 6, sy + k * 14, 4, (250, 250, 250))
    # cocoa mugs
    for mx_ in (280, 500, 940):
        d.rect([mx_, 762, mx_ + 34, 806], (120, 170, 210), r=6); d.arc([mx_ + 26, 770, mx_ + 46, 794], -90, 90, (120, 170, 210), 5)
        for k in range(2):
            ph = (t * 0.7 + k * 0.5) % 1; d.line([(mx_ + 10 + k * 12, 756 - ph * 30), (mx_ + 6 + k * 12, 740 - ph * 30)], (255, 255, 255), 3)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if OUTS <= t < OUTS + 1.6:
        a = ease((t - OUTS) / 0.2) * (1 - ease((t - OUTS - 1.3) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = '20 MINUTES LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 70, x0 + tw + 26, 136], radius=30, fill=mix((196, 132, 104), (14, 14, 20), a))
        dd.text((x0, 80), s, font=f, fill=mix((196, 132, 104), (250, 250, 250), a))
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
    if t >= OUTS:
        b = allb(t)
        Lh = ('BATCHES BURNT (ALL OF US)', f'x{b}', (247, 184, 58), pulse([a for a, _ in ALL]), [(247, 184, 58) if i < b else (50, 50, 60) for i in range(11)], 11)
        n = sum(1 for a in ARRIVE if t >= a) + 1
        R = ('FRIENDS AT THE TABLE', f'x{n}', (90, 220, 120), pulse(ARRIVE), [(90, 220, 120) if i < n else (50, 50, 60) for i in range(4)], 4)
    else:
        b = batch(t); col = (150, 150, 160) if b == 0 else (240, 80, 80)
        Lh = ('BATCHES BURNT', f'x{b}', col, pulse([a for a, _ in BATCH]), [col if i < b else (50, 50, 60) for i in range(3)], 3)
        if t >= BUZZ + 0.5: R = ('COOKIE SWAP', 'TONIGHT?!', (90, 220, 120), pulse([BUZZ + 0.5]), [(90, 220, 120)] * 3, 3)
        else:
            n = alarms(t); col = (150, 150, 160) if n == 0 else (240, 80, 80)
            R = ('SMOKE ALARM', f'x{n}', col, pulse(ALARM), [col if i < n else (50, 50, 60) for i in range(3)], 3)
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
    sc = kitchen(tt) if tt < OUTS else swap(tt)
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    hud(im, T)
    BY = PY + 150
    for j, (t0, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else BUZZ - 0.1
        if t0 <= T < end: bubble(im, MX + 40, BY + 20, txt, T - t0, 'think', MX + 20)
    for j, (t0, txt, who) in enumerate(SAYS):
        end = {0: OUTS - 0.1, 1: 20.1, 2: 22.2, 3: PUNCH - 0.2}[j]
        if not (t0 <= T < end): continue
        if who == 'me': bubble(im, MX + 40, BY + 20, txt, T - t0, 'say', MX + 20)
        elif who == 'f1': bubble(im, FR[0][0], PY + 260, txt, T - t0, 'co', FR[0][0])
        elif who == 'f3': bubble(im, FR[2][0] - 120, PY + 240, txt, T - t0, 'co', FR[2][0])
        else: bubble(im, ME2[0] + 60, PY + 250, txt, T - t0, 'say', ME2[0])
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('BAKING ALONE?', (245, 245, 245), 0.2), ('3 BATCHES. ALL BURNT.', (240, 80, 80), 0.7),
                    ('BAKING WITH FRIENDS?', (245, 245, 245), 1.6), ('11 BATCHES. ALL BURNT. BEST NIGHT.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“Oh taste and see', 'that Yahweh is good.', 'Blessed is the man', 'who takes refuge in him.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 740 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PSALM 34:8'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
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
