#!/usr/bin/env python3
"""Christmas cards with nobody to send them to (Junko format).
Scene A: her small apartment kitchen at night, city window, pendant lamp, box of 24 christmas cards on the table.
("BOUGHT 24 CHRISTMAS CARDS. TIME TO SPREAD JOY." -> "CARD #1: MOM." -> "CARD #2: ...ALSO MOM." ->
"CARD #3: MY DENTIST. HE SEEMED NICE." -> "21 CARDS LEFT. WHO ARE MY PEOPLE?")
Bible Meet notification from Ruth: "christmas cards!! what's your address?" -> "...THEY WANT MY ADDRESS??"
-> writing montage "CARD #4: RUTH. CARD #13: STILL GOING."
Scene B, ONE WEEK LATER: the apartment building mailroom, her box (3B) bursts with cards -> "MAIL?? THAT ISN'T A BILL??"
-> "ONE HAS GLITTER. IT'S EVERYWHERE NOW." -> Ruth (purple) walks in to check her box: "WAIT. YOU'RE 3B?? I'M 5A!"
-> "WE'VE SHARED A MAILROOM ALL YEAR??"
HUD A: CARDS LEFT IN THE BOX x24 -> x21 -> x11 + NAMES ON MY LIST x0 -> x1 -> x1 -> x2 -> x12
HUD B: CARDS IN MY MAILBOX x0 -> x9 + NEIGHBORS I KNOW x0 -> x1
Punchline card, verse (1 Thessalonians 1:2, WEB). app: notif (Ruth).
usage: python3 christmas-cards.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, MONTAGE, LATER, OPEN, ENTER, ARRIVE, PUNCH, VERSE, TOTAL = 9.6, 12.6, 14.8, 15.4, 18.4, 19.5, 23.6, 27.2, 31.4
THINK = [(0.3, 'BOUGHT 24 CHRISTMAS\nCARDS. TIME TO SPREAD JOY.'), (2.3, 'CARD #1: MOM.'), (4.1, 'CARD #2: ...ALSO MOM.'),
         (5.9, 'CARD #3: MY DENTIST.\nHE SEEMED NICE.'), (7.7, '21 CARDS LEFT.\nWHO ARE MY PEOPLE?')]
SAYS = [(11.0, '...THEY WANT\nMY ADDRESS??', 'me'), (MONTAGE, 'CARD #4: RUTH.\nCARD #13: STILL GOING.', 'me'),
        (OPEN + 0.2, "MAIL?? THAT\nISN'T A BILL??", 'me2'), (17.0, "ONE HAS GLITTER.\nIT'S EVERYWHERE NOW.", 'me2'),
        (ARRIVE + 0.2, "WAIT. YOU'RE 3B??\nI'M 5A!", 'ruth'), (21.6, "WE'VE SHARED A\nMAILROOM ALL YEAR??", 'me2')]
LEFT = [(0, 24), (2.3, 23), (4.1, 22), (5.9, 21)]
NAMES = [(0, 0), (2.3, 1), (5.9, 2)]
MX, MY, MS = 330, 830, 190            # scene A: her (sitting)
BX, BY_, BS = 300, 1000, 190          # scene B: her (standing)
RX = 800                              # Ruth stops here
RED, GREEN, PURPLE, GOLD = (200, 66, 70), (70, 140, 96), (150, 112, 190), (247, 184, 58)

def left_n(t):
    if t >= MONTAGE: return int(round(lerp(21, 11, ease((t - MONTAGE) / 2.0))))
    return [v for a, v in LEFT if t >= a][-1]
def names_n(t):
    if t >= MONTAGE: return int(round(lerp(2, 12, ease((t - MONTAGE) / 2.0))))
    return [v for a, v in NAMES if t >= a][-1]
def mail_n(t): return int(round(9 * ease((t - OPEN) / 1.0))) if t >= OPEN else 0

def glowpaste(im, glow):
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))

def card(d, x, y, w, h, col, ang=0.0, mark=True):
    """small christmas card / envelope centered at x,y, rotated by ang (radians)"""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda px, py: (x + px * ca - py * sa, y + px * sa + py * ca)
    d.poly([P(-w / 2 - 3, -h / 2 - 3), P(w / 2 + 3, -h / 2 - 3), P(w / 2 + 3, h / 2 + 3), P(-w / 2 - 3, h / 2 + 3)], mix(col, (0, 0, 0), 0.35))
    d.poly([P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)], col)
    if mark:
        d.poly([P(0, -h * 0.3), P(-w * 0.2, h * 0.2), P(w * 0.2, h * 0.2)], (250, 246, 236))
        c = P(0, -h * 0.34); d.cap(c[0], c[1], max(2, w * 0.05), GOLD)

def kitchen(t):
    warm = ease((t - BUZZ - 0.8) / 1.6)
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    FL = 860
    im.paste(vgrad(PW * SS, FL * SS, mix((70, 74, 112), (206, 150, 112), warm), mix((52, 56, 90), (170, 116, 88), warm)), (0, 0))
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((60, 52, 60), (130, 88, 64), warm), mix((34, 30, 38), (86, 56, 42), warm)), (0, FL * SS))
    d.rect([0, FL - 8, PW, FL + 4], mix((40, 40, 62), (110, 74, 54), warm))
    for i in range(6): d.line([(0, FL + 24 + i * i * 6 + i * 12), (PW, FL + 24 + i * i * 6 + i * 12)], mix((52, 46, 54), (112, 76, 56), warm), 3)
    # window with city at night
    wx, wy, ww, wh = 600, 120, 380, 320
    im.paste(vgrad(int(ww * SS), int(wh * SS), (18, 22, 48), (52, 58, 100)), (int(wx * SS), int(wy * SS)))
    for i in range(14):
        sx, sy = wx + 20 + (i * 71) % (ww - 40), wy + 14 + (i * 37) % 110; d.cap(sx, sy, 1.6 + 0.8 * math.sin(t * 3 + i), (230, 230, 255))
    for j, (bx, bw, bh) in enumerate(((600, 70, 150), (670, 50, 210), (720, 80, 120), (800, 60, 180), (860, 90, 140), (950, 40, 200))):
        top = wy + wh - bh; d.rect([bx, top, bx + bw, wy + wh], (30, 34, 60))
        for r_ in range(int(bh / 26)):
            for c_ in range(int(bw / 20)):
                if (r_ * 7 + c_ * 3 + j) % 4 == 0: d.rect([bx + 6 + c_ * 20, top + 10 + r_ * 26, bx + 16 + c_ * 20, top + 24 + r_ * 26], (255, 214, 120))
    d.rect([wx, wy, wx + ww, wy + wh], None, r=6, outline=(236, 228, 214), width=12)
    d.line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], (236, 228, 214), 8)
    d.rect([wx - 14, wy + wh, wx + ww + 14, wy + wh + 16], (236, 228, 214), r=4)
    # tiny garland on window
    for i in range(12):
        gx = wx + 10 + i * (ww - 20) / 11; gy = wy + 6 + math.sin(i / 11 * math.pi) * 22
        d.cap(gx, gy, 13, (50, 110, 70)); tw = 0.6 + 0.4 * math.sin(t * 4 + i * 1.3)
        c = [(255, 210, 120), (255, 120, 110), (140, 200, 255)][i % 3]; d.cap(gx, gy + 8, 5, tuple(int(v * tw) for v in c)); G(gx, gy + 8, 18, tuple(int(v * 0.45 * tw) for v in c))
    # fridge left with magnets + a photo of mom
    d.rect([20, 280, 200, FL], (226, 226, 222), r=14); d.line([(20, 470), (200, 470)], (190, 190, 186), 4)
    d.rect([170, 330, 182, 430], (180, 180, 176), r=4); d.rect([170, 500, 182, 620], (180, 180, 176), r=4)
    d.rect([50, 320, 120, 400], (250, 248, 240)); d.rect([56, 326, 114, 380], (150, 190, 220)); d.cap(85, 352, 12, (240, 234, 224))
    d.cap(85, 322, 7, RED); d.cap(60, 520, 10, GOLD); d.cap(130, 560, 9, GREEN)
    d.rect([60, 600, 140, 650], (250, 248, 240)); d.text((68, 610), 'MILK!', INTER('800', 16 * SS), (200, 66, 70))
    # wall calendar
    d.rect([260, 170, 400, 330], (250, 246, 238), r=6); d.rect([260, 170, 400, 210], RED, r=6); d.text((300, 176), 'DEC', INTER('800', 24 * SS), (255, 250, 240))
    for r_ in range(4):
        for c_ in range(5):
            cx_, cy_ = 278 + c_ * 25, 226 + r_ * 25; d.rect([cx_, cy_, cx_ + 16, cy_ + 14], (220, 214, 204), r=2)
    # pendant lamp over the table
    LX = 760
    d.line([(LX, 0), (LX, 470)], (40, 36, 34), 3)
    d.chord([LX - 70, 440, LX + 70, 540], 180, 360, (60, 70, 66)); d.rect([LX - 70, 488, LX + 70, 494], (50, 58, 54))
    lamp = 0.65 + 0.35 * warm
    d.chord([LX - 30, 478, LX + 30, 508], 0, 180, (255, 232, 170)); G(LX, 560, 300, (int(150 * lamp), int(104 * lamp), int(46 * lamp)))
    # chair behind her
    d.rect([170, 560, 196, FL], (126, 84, 58), r=8); d.rect([180, 760, 400, 784], (126, 84, 58), r=8); d.rect([370, 780, 390, FL], (106, 70, 48))
    # her
    writing = t < BUZZ + 0.9 or t >= MONTAGE
    sad = BUZZ - 1.9 <= t < BUZZ + 1.2 or t < 0
    if t < 2.3: mood, tilt = 'flat', 0.02
    elif t < 7.7: mood, tilt = 'flat', 0.06 + 0.03 * math.sin(t * 2)
    elif t < BUZZ + 1.2: mood, tilt = 'sad', 0.14
    elif t < MONTAGE: mood, tilt = 'smile', -0.06 + 0.05 * math.sin(t * 9)
    else: mood, tilt = 'smile', 0.05 * math.sin(t * 7)
    hand = S.person(d, MX, MY - 60, MS, None, 'sit', mood, None, ('bun', None), t, 1, 'phone', head_tilt=tilt)
    hx, hy = hand
    # table (after her: hides her lap)
    TT = 690
    d.rect([440, TT, 1060, TT + 26], (176, 120, 80), r=8); d.rect([440, TT + 22, 1060, TT + 40], (140, 92, 60), r=6)
    d.rect([470, TT + 40, 494, FL + 6], (140, 92, 60)); d.rect([1010, TT + 40, 1034, FL + 6], (140, 92, 60))
    # on table: box of cards (stack shrinks), done pile (grows), mug, tiny tree, candle
    left = left_n(t); done = 24 - left
    d.rect([560, TT - 30 - left * 1.6, 660, TT], (166, 46, 52), r=4)
    for i in range(min(left, 18)): d.line([(566, TT - 6 - i * 1.6 * 24 / 18), (654, TT - 6 - i * 1.6 * 24 / 18)], (230, 220, 210), 1)
    d.rect([556, TT - 34 - left * 1.6, 664, TT - 26 - left * 1.6], (190, 60, 66), r=3)
    for i in range(done):
        card(d, 820 + (i * 13) % 9 - 4, TT - 10 - i * 5, 92, 60, [(250, 246, 236), (236, 222, 200)][i % 2], math.radians((i * 23) % 11 - 5), mark=False)
        if i == done - 1: d.rect([838, TT - 26 - i * 5, 856, TT - 8 - i * 5], RED, r=2)
    d.rect([700, TT - 50, 744, TT], (240, 236, 228), r=6); d.arc([732, TT - 42, 760, TT - 16], 270, 90, (240, 236, 228), 6)
    for k_ in range(2):
        ph = (t * 0.6 + k_ * 0.5) % 1
        d.line([(712 + k_ * 16 + math.sin(t * 3 + k_) * 4, TT - 60 - ph * 40), (716 + k_ * 16 + math.sin(t * 3 + k_ + 1) * 4, TT - 80 - ph * 40)], (230, 230, 236), 3)
    # tiny tabletop tree
    TXC = 960
    for i, (ty, hw, hh) in enumerate(((TT - 150, 30, 60), (TT - 110, 44, 64), (TT - 70, 56, 60))):
        d.poly([(TXC, ty), (TXC - hw, ty + hh), (TXC + hw, ty + hh)], (50, 118, 78) if i % 2 else (60, 132, 88))
    d.rect([TXC - 22, TT - 14, TXC + 22, TT], (176, 70, 60), r=4)
    for i in range(9):
        lx = TXC + ((i * 29) % 70 - 35) * (0.3 + 0.7 * (i % 3) / 2); ly = TT - 130 + (i % 3) * 38 + (i * 11) % 14
        tw = 0.6 + 0.4 * math.sin(t * 4 + i * 1.7); c = [(255, 210, 120), (255, 120, 110), (140, 200, 255)][i % 3]
        d.cap(lx, ly, 5, tuple(int(v * tw) for v in c)); G(lx, ly, 18, tuple(int(v * 0.5 * tw) for v in c))
    d.cap(TXC, TT - 156, 9, (250, 210, 90)); G(TXC, TT - 156, 40, (120, 100, 40))
    # phone on table buzzing / in her hands
    holding_phone = BUZZ + 0.9 <= t < MONTAGE
    if not holding_phone:
        jit = math.sin(t * 90) * 3 if BUZZ <= t < BUZZ + 0.9 else 0
        lit = BUZZ <= t < BUZZ + 0.9
        d.rect([470 + jit, TT - 12, 530 + jit, TT], (230, 240, 255) if lit else (40, 40, 50), r=4)
        if lit: G(500, TT - 6, 60, (80, 110, 180))
    if holding_phone:
        d.rect([hx - 24, hy - 42, hx + 24, hy + 32], (40, 40, 50), r=8); d.rect([hx - 19, hy - 37, hx + 19, hy + 27], (150, 190, 240), r=6); G(hx, hy, 60, (30, 44, 74))
    elif writing:
        # card in her hands + pen
        card(d, hx + 6, hy - 6, 84, 58, RED if (int(left) % 2) else GREEN, -0.15)
        px_ = hx + 30 + math.sin(t * 14) * 8; py_ = hy - 14 + math.cos(t * 11) * 4
        d.line([(px_, py_), (px_ + 26, py_ - 34)], (40, 40, 50), 6)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.4) / 0.4))
        if kk > 0:
            big = im.resize((PW * SS, PH * SS)); S.notif(D(big), big, 220, 50, kk, 'Ruth', "christmas cards!! what's your address?")
            im = big.resize((PW, PH), Image.LANCZOS)
    return im

def mailroom(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    FL = 860
    im.paste(vgrad(PW * SS, FL * SS, (232, 214, 186), (210, 186, 156)), (0, 0))
    d.rect([0, 640, PW, FL], (120, 92, 72)); d.rect([0, 632, PW, 644], (150, 116, 90))
    # checker tile floor
    im.paste(vgrad(PW * SS, (PH - FL) * SS, (200, 190, 176), (150, 140, 128)), (0, FL * SS))
    for r_ in range(6):
        y0 = FL + r_ * r_ * 6 + r_ * 22; y1 = FL + (r_ + 1) ** 2 * 6 + (r_ + 1) * 22
        for c_ in range(-4, 14):
            if (r_ + c_) % 2: continue
            x0a = 540 + (c_ * 90 - 540) * (1 + r_ * 0.18); x1a = 540 + ((c_ + 1) * 90 - 540) * (1 + r_ * 0.18)
            x0b = 540 + (c_ * 90 - 540) * (1 + (r_ + 1) * 0.18); x1b = 540 + ((c_ + 1) * 90 - 540) * (1 + (r_ + 1) * 0.18)
            d.poly([(x0a, y0), (x1a, y0), (x1b, y1), (x0b, y1)], (120, 112, 104))
    # ceiling light
    d.rect([380, 0, 700, 26], (246, 244, 236), r=8); G(540, 20, 260, (90, 80, 60))
    # entry door with wreath (left)
    d.rect([40, 210, 220, FL], (110, 74, 52), r=6); d.rect([64, 236, 196, 520], (170, 200, 220), r=6)
    d.rect([64, 236, 196, 520], None, r=6, outline=(90, 60, 44), width=6); d.cap(196, 600, 9, GOLD)
    for i in range(16):
        a = i / 16 * 2 * math.pi; d.cap(130 + math.cos(a) * 44, 330 + math.sin(a) * 44, 15, (50, 116, 72) if i % 2 else (64, 132, 86))
    d.poly([(130, 370), (112, 400), (130, 388), (148, 400)], RED); d.cap(130, 372, 9, RED)
    # bulletin board
    d.rect([250, 200, 410, 340], (176, 132, 92), r=6); d.rect([260, 210, 400, 330], (206, 164, 116), r=4)
    for (x, y, w, h, c, ang) in ((272, 222, 56, 64, (250, 248, 236), -0.05), (340, 220, 50, 46, (250, 230, 120), 0.06), (300, 274, 60, 46, (180, 220, 250), 0.04)):
        card(d, x + w / 2, y + h / 2, w, h, c, ang, mark=False); d.cap(x + w / 2, y + 4, 4, RED)
    # mailbox bank
    MX0, MY0, CW, CH, NC, NR = 450, 150, 98, 86, 6, 5
    d.rect([MX0 - 20, MY0 - 20, MX0 + NC * CW + 20, MY0 + NR * CH + 20], (150, 120, 70), r=8)
    labels = [f'{r_ + 1}{"ABCDEF"[c_]}' for r_ in range(NR) for c_ in range(NC)]
    HER = (2, 1); RUTH = (4, 0)   # 3B, 5A (row index, col index)
    opened = t >= OPEN; ruth_open = t >= ARRIVE + 0.1
    for r_ in range(NR):
        for c_ in range(NC):
            x0, y0 = MX0 + c_ * CW, MY0 + r_ * CH
            d.rect([x0 + 4, y0 + 4, x0 + CW - 4, y0 + CH - 4], (206, 170, 96), r=5)
            is_open = ((r_, c_) == HER and opened) or ((r_, c_) == RUTH and ruth_open)
            if is_open:
                d.rect([x0 + 8, y0 + 8, x0 + CW - 8, y0 + CH - 8], (60, 44, 30), r=4)
                d.rect([x0 - 70, y0 + 6, x0 + 6, y0 + CH - 6], (226, 192, 116), r=5)  # door swung open
            else:
                d.rect([x0 + 12, y0 + 12, x0 + CW - 12, y0 + 30], (180, 144, 76), r=3)
                d.cap(x0 + CW - 20, y0 + CH - 22, 6, (140, 108, 56))
            f = INTER('800', 16 * SS); d.text((x0 + 14, y0 + CH - 32), labels[r_ * NC + c_], f, (110, 80, 40))
    # cards bursting out of 3B
    hx0, hy0 = MX0 + HER[1] * CW + CW / 2, MY0 + HER[0] * CH + CH / 2
    # her
    if t < OPEN + 0.3: mood, tilt = 'flat', 0.05
    elif t < ARRIVE: mood, tilt = 'laugh', 0.06 * math.sin(t * 11)
    elif t < 21.6: mood, tilt = 'smile', -0.04
    else: mood, tilt = 'laugh', 0.07 * math.sin(t * 12)
    hand = S.person(d, BX, BY_, BS, None, 'walk', mood, None, ('bun', None), 0.0, 1, 'phone', head_tilt=tilt)
    hx, hy = hand
    n = mail_n(t)
    cols = [RED, GREEN, (250, 246, 236), (120, 170, 220), GOLD, RED, GREEN, (236, 222, 200), PURPLE]
    for i in range(n):
        k = ease((t - OPEN - i * 0.1) / 0.5)
        tx = hx - 30 + i * 10; ty = hy - 30 - (i % 3) * 14
        cx = lerp(hx0, tx, k); cy = lerp(hy0, ty, k) - math.sin(k * math.pi) * 120
        card(d, cx, cy, 78, 54, cols[i], math.radians(-30 + i * 8) * k + (1 - k) * i)
    # glitter in the air + on her
    if t >= 17.0:
        rng = np.random.default_rng(3)
        for i in range(70):
            ph = rng.random(); gx = hx - 140 + rng.random() * 300; gy = hy - 260 + ((ph + (t - 17) * 0.25) % 1) * 560
            c = [(255, 220, 120), (255, 160, 200), (180, 220, 255)][i % 3]
            if math.sin(t * 9 + i) > -0.2: d.cap(gx, gy, 2.5 + (i % 2), c)
    # Ruth walks in from the right, to her box (5A)
    if t >= ENTER:
        kf = ease((t - ENTER) / (ARRIVE - ENTER)); rx = lerp(1180, RX, kf); walking = t < ARRIVE
        laugh = t >= 21.6
        rh = S.person(d, rx, BY_ - 10, 180, PURPLE, 'walk', 'laugh' if laugh else 'smile', None, ('long', None), t if walking else 0.0, 4,
                      'phone' if not walking else 'lap', head_tilt=(0.07 * math.sin(t * 11) if laugh else -0.06))
        if rh is not None and not walking:
            card(d, rh[0], rh[1] - 6, 78, 54, RED, 0.2); d.rect([rh[0] - 10, rh[1] - 20, rh[0] + 8, rh[1] - 4], (120, 170, 220), r=2)
    im = glowpaste(im, glow).resize((PW, PH), Image.LANCZOS)
    if LATER <= t < LATER + 1.5:
        a = ease((t - LATER) / 0.2) * (1 - ease((t - LATER - 1.2) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = 'ONE WEEK LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 50, x0 + tw + 26, 116], radius=30, fill=mix((226, 206, 176), (14, 14, 20), a))
        dd.text((x0, 60), s, font=f, fill=mix((226, 206, 176), (250, 250, 250), a))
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
    elif kind == 'co': fill, ol = (222, 200, 250), (70, 40, 110)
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
        l = left_n(t); nm = names_n(t)
        Lh = ('CARDS LEFT IN THE BOX', f'x{l}', (240, 80, 80), pulse([a for a, _ in LEFT[1:]] + [MONTAGE + 2.0]),
              [(240, 80, 80) if i < math.ceil(l / 2) else (50, 50, 60) for i in range(12)], 12)
        R = ('NAMES ON MY LIST', f'x{nm}', GOLD, pulse([2.3, 5.9, MONTAGE + 2.0]),
             [GOLD if i < nm else (50, 50, 60) for i in range(12)], 12)
    else:
        m = mail_n(t); nb = 1 if t >= 21.6 else 0
        Lh = ('CARDS IN MY MAILBOX', f'x{m}', (90, 220, 120), pulse([OPEN + 1.0]),
              [(90, 220, 120) if i < m else (50, 50, 60) for i in range(9)], 9)
        R = ('NEIGHBORS I KNOW', f'x{nb}', (190, 150, 240), pulse([21.6]),
             [(190, 150, 240) if i < nb else (50, 50, 60) for i in range(5)], 5)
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
    sc = kitchen(tt) if tt < LATER else mailroom(tt)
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
        if j == 3: end = ARRIVE + 0.1
        if not (t0 <= T < end): continue
        if who == 'me': bubble(im, MX + 120, BYB + 110, txt, T - t0, 'say', MX + 40)
        elif who == 'me2': bubble(im, BX + 60, BYB + 120, txt, T - t0, 'say', BX + 20)
        else: bubble(im, RX - 40, BYB + 60, txt, T - t0, 'co', RX)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('MY CHRISTMAS CARD LIST?', (245, 245, 245), 0.2), ('MOM. TWICE.', (240, 80, 80), 0.7),
                    ('ONE TEXT FROM SMALL GROUP?', (245, 245, 245), 1.6), ('OUT OF CARDS.', GOLD, 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“We always give thanks', 'to God for all of you,', 'mentioning you', 'in our prayers.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 730 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = '1 THESSALONIANS 1:2'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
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
