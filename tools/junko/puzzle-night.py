#!/usr/bin/env python3
"""Friday night vs a 1000-piece puzzle, alone (Junko format).
Scene A: her living room at night, lamp + moon window, a card table with a 1000-piece lighthouse puzzle, the box lid
propped up. ("FRIDAY NIGHT PLANS: A 1000-PIECE PUZZLE." -> "IT'S A LIGHTHOUSE. 60% OF IT IS SKY." ->
"PIECE #13. ALSO SKY." -> "POSTED A PIC. CAPTION: 'LIVING MY BEST LIFE.'" -> "...WHO AM I EVEN DOING THIS FOR?")
Bible Meet notification from Zoe: "saw your puzzle pic!! game night at mine?" -> "...SHE SAW MY PUZZLE PIC??"
-> "PACKING EVERY PIECE. EVEN THE SKY ONES."
Scene B, THAT NIGHT: Zoe's dining room, string lights, 4 friends round the table, puzzle almost done.
green: "YOU DID ALL THIS SKY?? ALONE??" -> me: "13 PIECES. 3 HOURS. I REGRET NOTHING." -> yellow: "...WAIT. ONE PIECE
IS MISSING." -> red: "FOUND IT! IT WAS IN THE CHIPS." (last piece pops in) -> me: "BEST FRIDAY NIGHT EVER."
HUD A: PIECES PLACED x0 -> x4 -> x13 (/1000) + HOURS ON THIS x1 -> x2 -> x3
HUD B: PIECES PLACED x13 -> x999 -> x1000 + FRIENDS AT THE TABLE x4
Punchline card, verse (1 Corinthians 12:27, WEB). app: notif (Zoe).
usage: python3 puzzle-night.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, LATER, FOUND, PUNCH, VERSE, TOTAL = 9.3, 14.0, 20.2, 23.8, 27.4, 31.4
THINK = [(0.3, 'FRIDAY NIGHT PLANS:\nA 1000-PIECE PUZZLE.'), (2.1, "IT'S A LIGHTHOUSE.\n60% OF IT IS SKY."),
         (3.9, 'PIECE #13.\nALSO SKY.'), (5.7, "POSTED A PIC. CAPTION:\n'LIVING MY BEST LIFE.'"),
         (7.5, '...WHO AM I EVEN\nDOING THIS FOR?')]
SAYS = [(10.7, '...SHE SAW MY\nPUZZLE PIC??', 'me'), (12.3, 'PACKING EVERY PIECE.\nEVEN THE SKY ONES.', 'me'),
        (14.8, 'YOU DID ALL THIS\nSKY?? ALONE??', 'green'), (16.6, '13 PIECES. 3 HOURS.\nI REGRET NOTHING.', 'me2'),
        (18.4, '...WAIT. ONE PIECE\nIS MISSING.', 'yellow'), (FOUND, 'FOUND IT! IT WAS\nIN THE CHIPS.', 'red'),
        (22.0, 'BEST FRIDAY\nNIGHT EVER.', 'me2')]
PLACED = [(0, 0), (2.1, 4), (3.9, 13)]
HOURS = [(0, 1), (3.9, 2), (7.5, 3)]
MX, MY, MS = 300, 830, 190            # scene A: her (sitting, facing right)
GREEN, RED, YELLOW, GOLD, SKYB = (86, 150, 108), (200, 84, 80), (236, 190, 70), (247, 184, 58), (120, 176, 230)
XB = {'me2': 210, 'green': 440, 'yellow': 660, 'red': 880}   # scene B seats (behind the table)

def placed_n(t):
    if t < LATER: return [v for a, v in PLACED if t >= a][-1]
    if t < FOUND + 1.0: return int(round(lerp(13, 999, ease((t - LATER - 0.3) / 1.2))))
    return 1000
def hours_n(t): return [v for a, v in HOURS if t >= a][-1]

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def lighthouse(w, h):
    """the puzzle picture (2x pixel size image)"""
    w2, h2 = int(w * SS), int(h * SS)
    im = vgrad(w2, h2, (96, 156, 222), (196, 226, 246)); d = ImageDraw.Draw(im)
    sea = int(h2 * 0.66)
    d.rectangle([0, sea, w2, h2], fill=(44, 104, 160))
    for i in range(5): d.line([(w2 * (0.05 + i * 0.2), sea + h2 * 0.08 + (i % 2) * h2 * 0.08), (w2 * (0.14 + i * 0.2), sea + h2 * 0.08 + (i % 2) * h2 * 0.08)], fill=(210, 230, 246), width=max(1, h2 // 60))
    for cx, cy, r in ((0.2, 0.2, 0.07), (0.27, 0.18, 0.09), (0.34, 0.21, 0.06)): d.ellipse([w2 * (cx - r), h2 * cy - w2 * r * 0.6, w2 * (cx + r), h2 * cy + w2 * r * 0.6], fill=(250, 250, 252))
    d.polygon([(w2 * 0.5, h2 * 0.8), (w2 * 0.98, h2 * 0.8), (w2, h2), (w2 * 0.45, h2)], fill=(110, 96, 86))
    lx, top, bot = w2 * 0.72, h2 * 0.22, h2 * 0.8; tw0, tw1 = w2 * 0.05, w2 * 0.08
    for k in range(5):
        y0 = top + (bot - top) * k / 5; y1 = top + (bot - top) * (k + 1) / 5
        a0 = tw0 + (tw1 - tw0) * k / 5; a1 = tw0 + (tw1 - tw0) * (k + 1) / 5
        d.polygon([(lx - a0, y0), (lx + a0, y0), (lx + a1, y1), (lx - a1, y1)], fill=(214, 64, 60) if k % 2 == 0 else (250, 248, 240))
    d.rectangle([lx - tw0 * 1.1, top - h2 * 0.09, lx + tw0 * 1.1, top], fill=(255, 226, 120))
    d.polygon([(lx - tw0 * 1.4, top - h2 * 0.09), (lx + tw0 * 1.4, top - h2 * 0.09), (lx, top - h2 * 0.17)], fill=(60, 60, 70))
    d.polygon([(lx, top - h2 * 0.05), (lx - w2 * 0.16, top - h2 * 0.1), (lx - w2 * 0.16, top)], fill=(255, 240, 180))
    return im

def piece(d, x, y, s, col, ang=0.0):
    """loose jigsaw piece (square + one knob) centered at x,y"""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)
    edge = mix(col, (0, 0, 0), 0.3)
    d.poly([P(-s / 2 - 2, -s / 2 - 2), P(s / 2 + 2, -s / 2 - 2), P(s / 2 + 2, s / 2 + 2), P(-s / 2 - 2, s / 2 + 2)], edge)
    d.poly([P(-s / 2, -s / 2), P(s / 2, -s / 2), P(s / 2, s / 2), P(-s / 2, s / 2)], col)
    kx, ky = P(s / 2 + s * 0.12, 0); d.cap(kx, ky, s * 0.2, col)
    kx, ky = P(0, -s / 2 - s * 0.1); d.cap(kx, ky, s * 0.18, col)

def living(t):
    warm = ease((t - BUZZ - 0.8) / 1.6)
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    FL = 860
    im.paste(vgrad(PW * SS, FL * SS, mix((66, 78, 110), (176, 130, 104), warm), mix((50, 60, 90), (144, 104, 84), warm)), (0, 0))
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((74, 60, 58), (128, 90, 64), warm), mix((40, 32, 34), (84, 58, 42), warm)), (0, FL * SS))
    d.rect([0, FL - 8, PW, FL + 4], mix((44, 46, 66), (110, 76, 56), warm))
    for i in range(6): d.line([(0, FL + 24 + i * i * 6 + i * 12), (PW, FL + 24 + i * i * 6 + i * 12)], mix((60, 50, 52), (112, 78, 58), warm), 3)
    # wallpaper stripes
    for i in range(0, PW, 90): d.rect([i, 0, i + 4, FL - 8], mix((60, 72, 104), (166, 122, 98), warm))
    # window + moon
    S.window(d, 640, 110, 300, 300, (226, 220, 208), (14, 18, 40), (44, 54, 96), t, panel=im)
    d.rect([626, 410, 954, 426], (226, 220, 208), r=4)
    # wall clock
    d.cap(470, 190, 56, (60, 52, 50)); d.cap(470, 190, 48, (246, 242, 232))
    for i in range(12):
        a = i / 12 * 2 * math.pi; d.cap(470 + math.sin(a) * 40, 190 - math.cos(a) * 40, 3, (80, 76, 76))
    hr = 10 + hours_n(t) + min(t, 9) * 0.05; mn = (t * 0.9) % 1
    ah, am = hr / 12 * 2 * math.pi, mn * 2 * math.pi
    d.line([(470, 190), (470 + math.sin(ah) * 24, 190 - math.cos(ah) * 24)], (40, 40, 44), 6)
    d.line([(470, 190), (470 + math.sin(am) * 36, 190 - math.cos(am) * 36)], (40, 40, 44), 4); d.cap(470, 190, 5, RED)
    # floor lamp left + shelf
    d.rect([86, 300, 96, FL], (60, 50, 44)); d.ell([50, FL - 14, 132, FL + 6], (60, 50, 44))
    d.poly([(40, 300), (142, 300), (120, 220), (62, 220)], (250, 222, 170)); G(91, 300, 220, (150, 106, 50))
    d.rect([200, 260, 400, 276], (120, 82, 58))
    for i, (bw, bh, bc) in enumerate([(24, 74, (90, 110, 150)), (20, 62, (190, 150, 90)), (28, 80, (150, 80, 76)), (22, 66, (80, 130, 100))]):
        xx = 214 + i * 30; d.rect([xx, 260 - bh, xx + bw, 260], bc, r=3)
    S.plant(d, 360, 260, (196, 120, 90), (90, 150, 96), t)
    # chair behind her
    d.rect([150, 560, 176, FL], (110, 78, 56), r=8); d.rect([160, 760, 390, 784], (110, 78, 56), r=8); d.rect([360, 780, 380, FL], (92, 64, 46))
    # her
    holding_phone = BUZZ + 0.9 <= t < 12.3
    if t < 2.1: mood, tilt = 'flat', 0.03
    elif t < 7.5: mood, tilt = 'flat', 0.06 + 0.03 * math.sin(t * 2)
    elif t < BUZZ + 1.2: mood, tilt = 'sad', 0.14
    else: mood, tilt = 'smile', -0.04 + 0.05 * math.sin(t * 8)
    hx, hy = S.person(d, MX, MY - 60, MS, None, 'sit', mood, None, ('bob', None), t, 1, 'phone', head_tilt=tilt)
    # card table (after her): top surface seen from slightly above
    TT, TB = 620, 700
    d.poly([(430, TT), (1030, TT), (1060, TB), (420, TB)], (104, 128, 104))
    d.rect([420, TB, 1060, TB + 18], (70, 92, 74), r=4)
    for lx in (444, 1030): d.rect([lx, TB + 18, lx + 16, FL + 4], (60, 56, 56))
    # puzzle board (dark cardboard) + placed sky pieces top-left
    bx0, bx1 = 520, 900
    d.poly([(bx0 + 6, TT + 8), (bx1 - 6, TT + 8), (bx1 + 4, TB - 8), (bx0 - 4, TB - 8)], (176, 150, 116))
    n = placed_n(t)
    for i in range(n):
        r_, c_ = (i // 7, i % 7) if i < 7 else (1 + (i - 7) // 4, (i - 7) % 4)
        x = bx0 + 2 + c_ * 22 + r_ * 1.5; y = TT + 10 + r_ * 15
        d.rect([x, y, x + 20, y + 13], mix(SKYB, (230, 240, 250), r_ * 0.3), r=2)
    # loose pieces (mostly sky blue)
    rng = np.random.default_rng(7)
    for i in range(34):
        px_ = 440 + rng.random() * 580; py_ = TT + 6 + rng.random() * (TB - TT - 14)
        if bx0 - 10 < px_ < bx1 + 10 and py_ < TB - 6: px_ = bx1 + 20 + rng.random() * 100 if i % 2 else 440 + rng.random() * 70
        col = [SKYB, (150, 196, 236), SKYB, (44, 104, 160), (214, 64, 60), (180, 210, 240)][i % 6]
        piece(d, px_, py_, 11, col, rng.random() * 3)
    # box lid propped up at the back, showing the lighthouse
    lid = lighthouse(190, 128)
    d.rect([706, TT - 150, 906, TT - 12], (40, 44, 60), r=6)
    im.paste(lid, (int(711 * SS), int((TT - 145) * SS)))
    d.text((716, TT - 142), '1000', INTER('800', 18 * SS), (255, 255, 255))
    # mug
    d.rect([960, TT - 40, 1000, TT + 6], (240, 236, 228), r=6); d.arc([990, TT - 32, 1016, TT - 8], 270, 90, (240, 236, 228), 6)
    # in her hands
    if holding_phone:
        d.rect([hx - 24, hy - 42, hx + 24, hy + 32], (40, 40, 50), r=8); d.rect([hx - 19, hy - 37, hx + 19, hy + 27], (150, 190, 240), r=6); G(hx, hy, 60, (30, 44, 74))
    elif t < BUZZ:
        piece(d, hx + 14, hy - 10, 26, SKYB, t * 1.7 if t < 7.5 else 0.3)
        jit = 0
        d.rect([960, TT + 14, 1016, TT + 26], (40, 40, 50), r=4)
    elif t >= 12.3:
        # packing: the puzzle box in her hands
        d.rect([hx - 58, hy - 36, hx + 62, hy + 36], (40, 44, 60), r=6)
        im.paste(lighthouse(110, 62), (int((hx - 53) * SS), int((hy - 31) * SS)))
    if BUZZ <= t < BUZZ + 0.9:
        jit = math.sin(t * 90) * 3; d.rect([960 + jit, TT + 14, 1016 + jit, TT + 26], (230, 240, 255), r=4); G(988, TT + 20, 60, (80, 110, 180))
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.4) / 0.4))
        if kk > 0:
            big = im.resize((PW * SS, PH * SS)); S.notif(D(big), big, 220, 50, kk, 'Zoe', 'saw your puzzle pic!! game night at mine?')
            im = big.resize((PW, PH), Image.LANCZOS)
    return im

def dining(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    class GL:
        @staticmethod
        def cap(x, y, r, c): G(x, y, r, c)
    FL = 860
    im.paste(vgrad(PW * SS, FL * SS, (196, 142, 108), (164, 112, 86)), (0, 0))
    im.paste(vgrad(PW * SS, (PH - FL) * SS, (122, 84, 60), (80, 54, 40)), (0, FL * SS))
    d.rect([0, 560, PW, FL], (176, 124, 92)); d.rect([0, 552, PW, 564], (210, 170, 130))
    for i in range(0, PW, 70): d.rect([i, 570, i + 3, FL - 8], (156, 108, 80))
    # window (night) + frames
    S.window(d, 60, 110, 220, 240, (236, 226, 210), (20, 24, 54), (60, 60, 110), t, panel=im)
    S.frames_on_wall(d, [(780, 150, 120, 150, (110, 74, 56), (130, 170, 210)), (920, 190, 90, 90, (110, 74, 56), (220, 170, 120))])
    # cross-stitch "game night" sign
    d.rect([380, 140, 640, 230], (250, 244, 232), r=8); d.rect([380, 140, 640, 230], None, r=8, outline=(140, 96, 70), width=6)
    f = PIX(34); d.text((404, 166), 'GAME NIGHT', f, (200, 84, 80))
    S.string_lights(d, GL, 0, PW, 40, t)
    # pendant lamp
    d.line([(540, 0), (540, 280)], (50, 40, 36), 3); d.chord([480, 260, 600, 330], 180, 360, (70, 90, 80)); G(540, 360, 320, (150, 108, 50))
    # friends + her behind the table
    found = t >= FOUND
    def mood_for(who):
        if t >= FOUND + 0.3: return 'laugh'
        if who == 'yellow' and 18.4 <= t < FOUND: return 'flat'
        return 'smile'
    def tilt(seed): return 0.07 * math.sin(t * 11 + seed) if t >= FOUND + 0.3 else -0.03 + 0.02 * math.sin(t * 2 + seed)
    SY = 720
    S.person(d, XB['me2'], SY, 168, None, 'sit', mood_for('me'), None, ('bob', None), t, 1, 'lap', head_tilt=tilt(0))
    S.person(d, XB['green'], SY, 160, GREEN, 'sit', mood_for('green'), None, ('bun', None), t, 3, 'lap', head_tilt=tilt(1))
    S.person(d, XB['yellow'], SY, 160, YELLOW, 'sit', mood_for('yellow'), None, ('long', None), t, 5, 'lap', head_tilt=tilt(2))
    rh = S.person(d, XB['red'], SY, 164, RED, 'sit', mood_for('red'), None, ('bun', None), t, 4, 'phone' if FOUND - 0.1 <= t < FOUND + 1.0 else 'lap', head_tilt=tilt(3))
    # table: top surface + front
    TT, TB = 630, 770
    d.poly([(90, TT), (990, TT), (1040, TB), (40, TB)], (150, 98, 66))
    d.rect([40, TB, 1040, TB + 26], (116, 74, 50), r=6)
    for lx in (70, 990): d.rect([lx, TB + 26, lx + 22, FL + 6], (100, 64, 44))
    # the puzzle (nearly done) with seams + a hole
    px0, py0, pw, ph = 330, TT + 14, 420, TB - TT - 26
    pic = lighthouse(pw, ph); im.paste(pic, (int(px0 * SS), int(py0 * SS)))
    for i in range(1, 14): d.line([(px0 + pw * i / 14, py0), (px0 + pw * i / 14, py0 + ph)], (60, 80, 110), 1)
    for j in range(1, 5): d.line([(px0, py0 + ph * j / 5), (px0 + pw, py0 + ph * j / 5)], (60, 80, 110), 1)
    d.rect([px0 - 4, py0 - 4, px0 + pw + 4, py0 + ph + 4], None, r=3, outline=(90, 70, 56), width=3)
    hc, hr_ = 3, 1; hx0, hy0 = px0 + pw * hc / 14, py0 + ph * hr_ / 5
    sky = (140, 186, 232)
    if not found or t < FOUND + 1.0:
        k = ease((t - FOUND - 0.2) / 0.8) if found else 0
        if k < 1: d.rect([hx0 - 1, hy0 - 1, hx0 + pw / 14 + 1, hy0 + ph / 5 + 1], (40, 28, 22))
        if found and rh is not None:
            sx, sy = rh[0], rh[1] - 10
            px_, py_ = lerp(sx, hx0 + pw / 28, k), lerp(sy, hy0 + ph / 10, k) - math.sin(k * math.pi) * 140
            G(px_, py_, 70, (120, 100, 50)); piece(d, px_, py_, lerp(44, pw / 14, k), sky, (1 - k) * 2)
    if t >= FOUND + 1.0:
        a = 1 - ease((t - FOUND - 1.0) / 1.2)
        if a > 0:
            G(hx0 + pw / 28, hy0 + ph / 10, 160 * a + 20, (int(200 * a), int(160 * a), int(60 * a)))
            for i in range(10):
                ang = i / 10 * 2 * math.pi; rr = 40 + (1 - a) * 90
                d.cap(hx0 + pw / 28 + math.cos(ang) * rr, hy0 + ph / 10 + math.sin(ang) * rr * 0.6, 5 * a + 1, GOLD)
    # chips bowl (in front of red) with crumbs, mugs, game box
    d.chord([820, TT + 16, 960, TT + 80], 0, 180, (220, 96, 70)); d.ell([820, TT + 30, 960, TT + 56], (238, 200, 110))
    for i in range(6): d.cap(838 + i * 20, TT + 38 - (i % 2) * 6, 10, (244, 210, 120))
    for mx_ in (150, 250):
        d.rect([mx_, TT + 30, mx_ + 38, TT + 76], (240, 236, 228), r=6)
        for kq in range(2):
            ph_ = (t * 0.6 + kq * 0.5) % 1; d.line([(mx_ + 12 + kq * 14, TT + 24 - ph_ * 40), (mx_ + 14 + kq * 14, TT + 6 - ph_ * 40)], (250, 246, 240), 3)
    d.rect([140, TT + 84, 300, TT + 108], (40, 44, 60), r=4); d.rect([146, TT + 88, 294, TT + 104], (96, 156, 222), r=3)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if LATER <= t < LATER + 1.5:
        a = ease((t - LATER) / 0.2) * (1 - ease((t - LATER - 1.2) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = 'THAT NIGHT...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 50, x0 + tw + 26, 116], radius=30, fill=mix((196, 142, 108), (14, 14, 20), a))
        dd.text((x0, 60), s, font=f, fill=mix((196, 142, 108), (250, 250, 250), a))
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
    elif kind == 'yellow': fill, ol = (252, 234, 170), (120, 84, 10)
    elif kind == 'red': fill, ol = (250, 200, 196), (120, 34, 30)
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
    n = placed_n(t)
    Lh = ('PIECES PLACED', f'x{n}', (240, 80, 80) if t < LATER else (90, 220, 120), pulse([2.1, 3.9, LATER + 1.5, FOUND + 1.0]),
          [((240, 80, 80) if t < LATER else (90, 220, 120)) if i < max(1 if n else 0, round(n / 100)) else (50, 50, 60) for i in range(10)], 10)
    if t < LATER:
        hrs = hours_n(t)
        R = ('HOURS ON THIS', f'x{hrs}', GOLD, pulse([3.9, 7.5]), [GOLD if i < hrs else (50, 50, 60) for i in range(5)], 5)
    else:
        R = ('FRIENDS AT THE TABLE', 'x4', (190, 150, 240), pulse([LATER + 0.4]), [(190, 150, 240) if i < 4 else (50, 50, 60) for i in range(5)], 5)
    for cx, (lab, val, col, pz, sq, nsq) in ((290, Lh), (790, R)):
        f = PIX(30)
        while d.textlength(lab, font=f) > 470: f = PIX(f.size - 1)
        tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz); tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        if lab == 'PIECES PLACED':
            fs = INTER('700', 22); s = '/ 1000'; d.text((cx + tw / 2 + 10, 300 - (pz - 1) * 10), s, font=fs, fill=(120, 120, 130))
        x0 = cx - (nsq * 26 - 6) / 2
        for i in range(nsq):
            x = x0 + i * 26; d.rounded_rectangle([x, 352, x + 20, 372], radius=4, fill=sq[i])
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    tt = min(T, PUNCH)
    sc = living(tt) if tt < LATER else dining(tt)
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    if LATER - 0.25 <= T < LATER + 0.25:   # dip at the cut
        a = 1 - abs(T - LATER) / 0.25; im = Image.blend(im, Image.new('RGB', (W, H), (10, 10, 14)), a * 0.9)
    hud(im, T)
    BYB = PY + 150
    for j, (t0, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else BUZZ - 0.05
        if t0 <= T < end: bubble(im, MX + 120, BYB + 60, txt, T - t0, 'think', MX + 40)
    for j, (t0, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else PUNCH - 0.2
        if j == 1: end = LATER - 0.3
        if not (t0 <= T < end): continue
        if who == 'me': bubble(im, MX + 120, BYB + 80, txt, T - t0, 'say', MX + 40)
        elif who == 'me2': bubble(im, XB['me2'] + 140, BYB + 40, txt, T - t0, 'say', XB['me2'])
        else: bubble(im, XB[who], BYB + 40, txt, T - t0, who, XB[who])
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('ME VS 1000 PIECES, ALONE?', (245, 245, 245), 0.2), ('13 PIECES. ALL SKY.', (240, 80, 80), 0.7),
                    ('4 FRIENDS + SNACKS?', (245, 245, 245), 1.6), ('1000 PIECES. ONE IN THE CHIPS.', GOLD, 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“Now you are', 'the body of Christ,', 'and members', 'individually.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 730 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = '1 CORINTHIANS 12:27'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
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
