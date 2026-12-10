#!/usr/bin/env python3
"""Birthday alone on the balcony (Junko format).
Scene A: her apartment balcony at night (city skyline, moon, railing, sliding glass door on the left, little bistro
table). She sits alone with ONE cupcake + one candle. ("MY BIRTHDAY. TOLD NOBODY." -> "BOUGHT MYSELF A CUPCAKE.
VERY MATURE." -> "SANG HAPPY BIRTHDAY. TO MYSELF. QUIETLY." -> hands together: "MAKE A WISH... MAYBE ONE FRIEND?")
Behind her the lights inside flick on and three silhouettes sneak past the glass door. She doesn't notice.
Scene B: the door slides open: bunting, balloons, party hats, a giant cake, 3 friends. green: "SURPRISE!!!" ->
me: "HOW ARE YOU IN MY APARTMENT??" -> red: "YOUR LANDLORD GOES TO OUR CHURCH." -> purple: "YOU'RE ON THE CHURCH
BIRTHDAY LIST." -> me: "THERE'S A LIST??" -> green: "OK. NOW WE SING. LOUDLY." -> me: "WISH GRANTED. TIMES FOUR."
HUD A: PEOPLE WHO KNOW IT'S MY BIRTHDAY x0 + PEOPLE SINGING x0 -> x1
HUD B: PEOPLE WHO KNOW x3 -> x4 (landlord) + PEOPLE SINGING x1 -> x4
Punchline card, verse (Romans 12:15, WEB). app: none (friends just show up).
usage: python3 birthday-balcony.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..d.mp4 + list.txt (silent)."""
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

LIGHTS, LATER, PUNCH, VERSE, TOTAL = 9.4, 10.6, 24.6, 28.4, 32.4
THINK = [(0.3, 'MY BIRTHDAY.\nTOLD NOBODY.', 2.7), (2.8, 'BOUGHT MYSELF A\nCUPCAKE. VERY MATURE.', 5.2),
         (5.3, 'SANG HAPPY BIRTHDAY.\nTO MYSELF. QUIETLY.', 7.7), (7.8, 'MAKE A WISH...\nMAYBE ONE FRIEND?', 10.4)]
SAYS = [(10.9, 'SURPRISE!!!', 'green', 12.6), (12.7, 'HOW ARE YOU IN\nMY APARTMENT??', 'me', 14.6),
        (14.7, 'YOUR LANDLORD GOES\nTO OUR CHURCH.', 'red', 16.7), (16.8, "YOU'RE ON THE CHURCH\nBIRTHDAY LIST.", 'purple', 18.6),
        (18.7, "THERE'S A LIST??", 'me', 20.2), (20.3, 'OK. NOW WE SING.\nLOUDLY.', 'green', 22.0),
        (22.1, 'WISH GRANTED.\nTIMES FOUR.', 'me', 24.4)]
MX, MY, MS = 420, 742, 182             # her, sitting on a bistro chair
TX = 640                               # bistro table centre
XB = {'green': 215, 'purple': 850, 'red': 990}
GREEN, RED, PURPLE, GOLD = (86, 150, 108), (200, 84, 80), (150, 112, 190), (247, 184, 58)
FL = 840
SING_T = 20.6

def know_n(t):
    if t < LATER + 0.3: return 0
    return 3 if t < 15.0 else 4
def sing_n(t):
    if t < 5.5: return 0
    if t < SING_T: return 1
    return 4

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def head_pos(x, y, s, pose, mood, tilt, t, seed):
    sad = mood in ('sad', 'flat'); breathe = math.sin(t * 2.2 + seed) * s * 0.012
    if pose == 'sit': hip = (x, y - s * 0.1)
    else: hip = (x, y - s * 0.95 + abs(math.sin(t * 6 + seed)) * s * 0.035)
    neck = (hip[0] + (s * 0.06 if sad else 0), hip[1] - s * 1.05 + (s * 0.16 if sad else 0) + breathe)
    r = s * 0.34
    return neck[0] + tilt * s * 0.4 + (s * 0.08 if sad else 0), neck[1] - r * (0.55 if sad else 1.25), r

def party_hat(d, hx, hy, r, col, tilt=0.0):
    bx = hx + tilt * r * 0.6
    base_y = hy - r * 0.72
    ax, ay = bx + tilt * r * 1.2, base_y - r * 1.35
    d.poly([(bx - r * 0.5, base_y), (bx + r * 0.5, base_y), (ax, ay)], col)
    for k in (0.3, 0.6):
        d.cap(lerp(bx - r * 0.15, ax, k), lerp(base_y, ay, k), r * 0.08, (255, 255, 255))
    d.cap(ax, ay, r * 0.16, (255, 236, 150))

def person_h(d, x, y, s, shirt, pose, mood, hair, t, seed, arm='lap', tilt=0.0, hat=None):
    tt = t if pose == 'sit' else 0.0
    S.person(d, x, y, s, shirt, pose, mood, None, (hair, None), tt, seed, arm, head_tilt=tilt)
    if hat:
        hx, hy, r = head_pos(x, y, s, pose, mood, tilt, tt, seed); party_hat(d, hx, hy, r, hat, tilt)

def cupcake(d, G, x, y, t, lit=True):
    d.poly([(x - 30, y - 40), (x + 30, y - 40), (x + 22, y), (x - 22, y)], (120, 170, 220))
    for i in range(5): d.line([(x - 24 + i * 12, y - 38), (x - 18 + i * 9, y - 2)], (96, 146, 196), 2)
    d.chord([x - 36, y - 78, x + 36, y - 22], 180, 360, (246, 170, 196)); d.rect([x - 36, y - 52, x + 36, y - 38], (246, 170, 196), r=7)
    for dx, dy, c in ((-16, -60, (255, 230, 120)), (8, -66, (140, 210, 255)), (20, -54, (255, 255, 255))): d.cap(x + dx, y + dy, 3, c)
    d.rect([x - 3, y - 108, x + 3, y - 70], (250, 244, 230), r=2)
    for k in range(3): d.line([(x - 3, y - 102 + k * 11), (x + 3, y - 98 + k * 11)], (220, 90, 110), 2)
    if lit:
        fl = 1 + 0.15 * math.sin(t * 14)
        d.ell([x - 6 * fl, y - 132, x + 6 * fl, y - 108], (255, 206, 100)); d.cap(x, y - 114, 3, (255, 250, 220))
        G(x, y - 118, 90 * fl, (160, 110, 50))

def big_cake(d, G, x, y, t):
    d.ell([x - 120, y - 14, x + 120, y + 14], (250, 250, 250))
    d.rect([x - 100, y - 86, x + 100, y], (250, 236, 220), r=10); d.rect([x - 100, y - 86, x + 100, y - 66], (246, 150, 180), r=10)
    for i in range(9): d.cap(x - 88 + i * 22, y - 64, 9, (246, 150, 180))
    d.rect([x - 66, y - 146, x + 66, y - 82], (250, 236, 220), r=10); d.rect([x - 66, y - 146, x + 66, y - 128], (140, 200, 236), r=10)
    for i in range(6): d.cap(x - 55 + i * 22, y - 126, 8, (140, 200, 236))
    for i, cc in enumerate([(255, 120, 120), (255, 214, 90), (120, 210, 150), (140, 170, 255), (220, 140, 230)]):
        cx = x - 48 + i * 24; d.rect([cx - 3, y - 180, cx + 3, y - 146], cc, r=2)
        fl = 1 + 0.15 * math.sin(t * 13 + i)
        d.ell([cx - 5 * fl, y - 200, cx + 5 * fl, y - 180], (255, 206, 100)); G(cx, y - 188, 50, (140, 96, 40))

def balloon(d, x, y, col, t, seed):
    bx = x + math.sin(t * 1.6 + seed) * 8; by = y + math.sin(t * 2.1 + seed) * 5
    d.line([(bx, by + 46), (bx - 6, by + 110), (x, 600)], (230, 230, 230), 2)
    d.ell([bx - 36, by - 46, bx + 36, by + 46], col); d.ell([bx - 20, by - 34, bx - 6, by - 10], mix(col, (255, 255, 255), 0.5))
    d.poly([(bx - 6, by + 52), (bx + 6, by + 52), (bx, by + 44)], col)

def room_base(t, warm, inside):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    # night sky
    im.paste(vgrad(PW * SS, FL * SS, mix((14, 18, 44), (34, 30, 74), warm), mix((52, 54, 104), (150, 92, 118), warm)), (0, 0))
    for i in range(26):
        sx, sy = 380 + (i * 61) % 690, 30 + (i * 43) % 260; tw = 0.5 + 0.5 * math.sin(t * 3 + i)
        d.cap(sx, sy, 1.5 + tw, (230, 230, 255))
    d.cap(930, 110, 42, (244, 240, 214)); G(930, 110, 140, (60, 60, 80))
    # skyline behind the railing
    rng = np.random.default_rng(7)
    xs = 360
    while xs < PW:
        bw = int(rng.integers(60, 120)); bh = int(rng.integers(170, 330)); top = 640 - bh
        d.rect([xs, top, xs + bw, 640], mix((28, 32, 62), (60, 44, 80), warm))
        for wy in range(top + 14, 630, 22):
            for wx in range(xs + 10, xs + bw - 14, 20):
                if rng.random() < 0.45: d.rect([wx, wy, wx + 9, wy + 10], (250, 214, 130))
        xs += bw + int(rng.integers(4, 18))
    # building wall + sliding glass door (left)
    d.rect([0, 0, 360, FL], mix((70, 72, 96), (176, 120, 96), warm))
    for yy in range(30, FL, 48): d.line([(0, yy), (360, yy)], mix((60, 62, 86), (156, 104, 84), warm), 2)
    d.rect([40, 170, 330, FL], (40, 40, 52), r=4)
    if inside > 0:
        g = vgrad(int(262 * SS), int((FL - 186) * SS), (40, 44, 70), (30, 30, 48))
        gw = vgrad(int(262 * SS), int((FL - 186) * SS), (250, 206, 140), (210, 150, 100))
        im.paste(Image.blend(g, gw, inside), (int(54 * SS), int(184 * SS)))
        G(190, 420, 170 * inside, (int(90 * inside), int(60 * inside), int(30 * inside)))
    else:
        im.paste(vgrad(int(262 * SS), int((FL - 186) * SS), (40, 44, 70), (30, 30, 48)), (int(54 * SS), int(184 * SS)))
    d.line([(186, 184), (186, FL)], (40, 40, 52), 10)
    d.poly([(70, 200), (110, 200), (62, 300), (62, 240)], mix((60, 64, 92), (255, 236, 200), inside))  # glint
    # balcony deck
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((92, 70, 64), (156, 108, 80), warm), mix((50, 38, 40), (96, 66, 52), warm)), (0, FL * SS))
    for i in range(7): d.line([(0, FL + 14 + i * i * 6 + i * 10), (PW, FL + 14 + i * i * 6 + i * 10)], mix((70, 54, 50), (128, 88, 64), warm), 3)
    # railing
    RC = mix((40, 42, 60), (70, 50, 52), warm)
    d.rect([330, 596, PW, 612], RC, r=4); d.rect([330, 720, PW, 730], RC)
    for x in range(350, PW, 34): d.rect([x, 612, x + 7, FL], RC)
    d.rect([330, FL - 6, PW, FL + 4], RC)
    # potted plant
    S.plant(d, 1020, FL, (150, 90, 70), mix((60, 100, 90), (90, 150, 90), warm), t)
    return im, d, G, glow

def table(d, G, x):
    d.rect([x - 8, 660, x + 8, FL], (48, 48, 58)); d.ell([x - 60, FL - 12, x + 60, FL + 6], (48, 48, 58))
    d.ell([x - 120, 640, x + 120, 672], (58, 58, 70)); d.ell([x - 120, 634, x + 120, 664], (90, 92, 108))

def chair(d, x):
    d.rect([x - 60, 520, x - 48, FL], (48, 48, 58), r=5); d.rect([x + 58, 700, x + 70, FL], (48, 48, 58), r=5)
    d.arc([x - 66, 470, x + 10, 560], 180, 300, (48, 48, 58), 10)

def silhouettes(d, t):
    for i, (dx, hs) in enumerate(((0, 'bun'), (80, 'long'), (160, 'bob'))):
        x = 80 + dx + (t - LIGHTS) * 30
        if x > 300: continue
        c = (150, 98, 70)
        d.cap(x, 470 + (i % 2) * 8, 34, c); d.rect([x - 34, 500 + (i % 2) * 8, x + 34, 700], c, r=28)
        if hs == 'bun': d.cap(x - 6, 430, 14, c)

def scene_a(t):
    inside = ease((t - LIGHTS) / 0.15)
    im, d, G, glow = room_base(t, 0.0, inside)
    if inside > 0.5: silhouettes(d, t)
    chair(d, MX)
    if t < 5.3: mood, tilt, arm = 'sad', 0.08 + 0.02 * math.sin(t * 1.4), 'lap'
    elif t < 7.8: mood, tilt, arm = 'flat', -0.05 + 0.05 * math.sin(t * 3.0), 'lap'
    else: mood, tilt, arm = 'closed', 0.04, 'pray'
    S.person(d, MX, MY, MS, None, 'sit', mood, None, ('bun', None), t, 1, arm, head_tilt=tilt)
    table(d, G, TX)
    cupcake(d, G, TX + 10, 650, t)
    # tiny music notes while she sings quietly
    if 5.3 <= t < 7.7:
        for i in range(2):
            ph = ((t - 5.3) * 0.7 + i * 0.5) % 1
            nx, ny = MX + 60 + i * 30 + ph * 40, 540 - ph * 70
            d.cap(nx, ny, 6, (200, 200, 220)); d.line([(nx + 5, ny), (nx + 5, ny - 22)], (200, 200, 220), 2)
    return glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)

def scene_b(t):
    im, d, G, glow = room_base(t, 1.0, 0.6)
    # door slid open: a gap of warm light
    class GL:
        @staticmethod
        def cap(x, y, r, c): G(x, y, r, c)
    S.string_lights(d, GL, 340, 1080, 470, t)
    # bunting across the top
    pts = [(40 + k * 25, 40 + math.sin(k / 40 * math.pi) * 40) for k in range(41)]
    d.line(pts, (240, 240, 240), 2)
    cols = [(240, 96, 110), (255, 200, 80), (110, 190, 150), (120, 160, 240), (200, 130, 220)]
    for i in range(0, 40, 2):
        (x0, y0), (x1, y1) = pts[i], pts[i + 2] if i + 2 < len(pts) else pts[-1]
        d.poly([(x0 + 2, y0), (x1 - 2, y1), ((x0 + x1) / 2, (y0 + y1) / 2 + 40)], cols[(i // 2) % 5])
    for x, c, sd in ((420, (240, 96, 110), 0), (480, (255, 200, 80), 1), (770, (120, 160, 240), 2), (1040, (200, 130, 220), 3)):
        balloon(d, x, 300 + sd * 14, c, t, sd)
    singing = t >= SING_T
    def mood_for(who):
        if singing: return 'laugh'
        if who == 'me' and 12.7 <= t < 14.6: return 'flat'
        if who == 'me' and 18.7 <= t < 20.2: return 'flat'
        return 'smile'
    def tilt(seed): return 0.08 * math.sin(t * 10 + seed) if singing else -0.04 + 0.03 * math.sin(t * 2 + seed)
    jump = lambda seed: (-abs(math.sin(t * 7 + seed)) * 14 if (t < LATER + 1.6 or singing) else 0)
    person_h(d, XB['green'], 905 + jump(0), 172, GREEN, 'walk', mood_for('green'), 'long', t, 3, 'lap', tilt(1), (255, 200, 80))
    chair(d, MX)
    person_h(d, MX, MY, MS, None, 'sit', mood_for('me'), 'bun', t, 1, 'lap', tilt(0) - (0.08 if 12.7 <= t < 14.6 else 0), (240, 96, 110))
    person_h(d, XB['purple'], 905 + jump(2), 166, PURPLE, 'walk', mood_for('purple'), 'bob', t, 5, 'lap', tilt(2), (110, 190, 150))
    person_h(d, XB['red'], 905 + jump(3), 170, RED, 'walk', mood_for('red'), 'bun', t, 4, 'lap', tilt(3), (120, 160, 240))
    table(d, G, TX)
    cupcake(d, G, TX + 90, 652, t, lit=False)
    big_cake(d, G, TX - 20, 652, t)
    if singing:
        for i in range(6):
            ph = ((t - SING_T) * 0.8 + i / 6) % 1
            nx = (300, 560, 700, 1050, 330, 690)[i] + math.sin(t * 3 + i) * 16; ny = 440 - ph * 150
            c = cols[i % 5]; d.cap(nx, ny, 10, c); d.line([(nx + 9, ny), (nx + 9, ny - 34)], c, 4); d.line([(nx + 9, ny - 34), (nx + 24, ny - 26)], c, 4)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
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
    elif kind == 'purple': fill, ol = (226, 210, 246), (70, 40, 110)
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
    n = know_n(t)
    Lh = ("PEOPLE WHO KNOW IT'S MY BIRTHDAY", f'x{n}', (240, 80, 80) if n == 0 else (90, 220, 120), pulse([LATER + 0.3, 15.0]),
          [(90, 220, 120) if i < n else (50, 50, 60) for i in range(4)], 4)
    c = sing_n(t)
    R = ('PEOPLE SINGING HAPPY BIRTHDAY', f'x{c}', GOLD, pulse([5.5, SING_T]), [GOLD if i < c else (50, 50, 60) for i in range(4)], 4)
    for cx, (lab, val, col, pz, sq, nsq) in ((290, Lh), (790, R)):
        f = PIX(30)
        while d.textlength(lab, font=f) > 470: f = PIX(f.size - 1)
        tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz); tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        x0 = cx - (nsq * 26 - 6) / 2
        for i in range(nsq):
            x = x0 + i * 26; d.rounded_rectangle([x, 352, x + 20, 372], radius=4, fill=sq[i])
    if 7.0 <= t < LATER and c == 1:
        f = PIX(24); s = '(QUIETLY)'; tw = d.textlength(s, font=f); d.text((790 - tw / 2, 384), s, font=f, fill=(120, 120, 130))
    if t >= SING_T and t < PUNCH:
        f = PIX(24); s = '(LOUDLY)'; tw = d.textlength(s, font=f); d.text((790 - tw / 2, 384), s, font=f, fill=GOLD)
    if 15.0 <= t < PUNCH:
        f = PIX(24); s = '(+ LANDLORD)'; tw = d.textlength(s, font=f); d.text((290 - tw / 2, 384), s, font=f, fill=(120, 120, 130))
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    tt = min(T, PUNCH)
    sc = scene_a(tt) if tt < LATER else scene_b(tt)
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    if LATER - 0.2 <= T < LATER + 0.2:
        a = 1 - abs(T - LATER) / 0.2; im = Image.blend(im, Image.new('RGB', (W, H), (255, 236, 200)), a * 0.85)
    hud(im, T)
    BY = PY + 150
    for t0, txt, end in THINK:
        if t0 <= T < end: bubble(im, MX + 150, BY + 40, txt, T - t0, 'think', MX + 30)
    for t0, txt, who, end in SAYS:
        if not (t0 <= T < end): continue
        if who == 'me': bubble(im, MX + 130, BY + 20, txt, T - t0, 'say', MX + 20)
        elif who == 'green': bubble(im, XB['green'] + 120, BY + 20, txt, T - t0, 'green', XB['green'])
        else: bubble(im, XB[who] - 120, BY + 20, txt, T - t0, who, XB[who] - 10)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('MY BIRTHDAY, ALONE?', (245, 245, 245), 0.2), ('1 CUPCAKE. 1 VERY QUIET SONG.', (240, 80, 80), 0.7),
                    ('MY BIRTHDAY + FRIENDS?', (245, 245, 245), 1.6), ('1 GIANT CAKE. 4 OFF-KEY SINGERS.', GOLD, 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 64)
            L = ['“Rejoice with those', 'who rejoice.', 'Weep with those', 'who weep.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 740 + i * 90 + (i >= 2) * 30), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'ROMANS 12:15'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1150), r, font=fr, fill=mix((8, 8, 12), GOLD, ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, LATER), ('b', LATER, PUNCH), ('c', PUNCH, VERSE), ('d', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
