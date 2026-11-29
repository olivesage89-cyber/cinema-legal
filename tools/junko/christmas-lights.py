#!/usr/bin/env python3
"""Untangling the Christmas lights alone (Junko format): living room at night, snow outside, a bare tree. She sits on an
ottoman with a giant knot of lights in her lap; the KNOTS counter keeps climbing ("THIS WILL TAKE 5 MINUTES." ->
"HOW ARE THERE MORE KNOTS THAN LIGHTS?" -> "I PUT THESE AWAY PERFECTLY. ALLEGEDLY." -> "WHO IS THIS TREE EVEN FOR?").
Phone buzzes: Naomi "is your tree up yet?? we're outside with cocoa" -> "...IT IS NOT." -> knock, two friends walk in:
"WHO PACKED THESE LIKE THIS??" -> "...PAST ME." -> knots x9 -> x0, ornaments x0 -> x24, the tree lights up:
"OK NOW IT'S CHRISTMAS."
HUD: KNOTS IN THE LIGHTS x1 -> x9 -> x0 + ORNAMENTS ON THE TREE x0 -> x24.
Punchline card, verse (John 1:5, WEB). app: notif (Naomi).
usage: python3 christmas-lights.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, KNOCK, ENTER, ARRIVE, UNT0, UNT1, LIT, PUNCH, VERSE, TOTAL = 12.6, 15.7, 16.1, 17.6, 18.2, 20.8, 21.0, 23.4, 27.2, 31.0
THINK = [(0.6, 'THIS WILL TAKE\n5 MINUTES.'), (3.6, 'HOW ARE THERE MORE\nKNOTS THAN LIGHTS?'),
         (6.6, 'I PUT THESE AWAY\nPERFECTLY. ALLEGEDLY.'), (9.6, 'WHO IS THIS\nTREE EVEN FOR?')]
SAYS = [(15.0, '...IT IS NOT.', 'me'), (ARRIVE + 0.2, 'WHO PACKED THESE\nLIKE THIS??', 'f1'), (19.5, '...PAST ME.', 'me'),
        (LIT + 0.2, "OK NOW IT'S\nCHRISTMAS.", 'f2')]
END_SAY = PUNCH - 0.2
KNOTS = [(0, 1), (0.9, 2), (3.9, 4), (6.9, 6), (9.9, 9)]
MX, SY, S0 = 560, 700, 170            # her x, seat y, size
F1X, F2X, FY, FS = 750, 915, 905, 160  # friends: x, feet y, size
TX, TTOP, TBOT = 270, 190, 760         # tree
FL = 640
rng = np.random.default_rng(7)
ORN = []
while len(ORN) < 24:
    y = rng.uniform(TTOP + 90, TBOT - 40); half = (y - TTOP) / (TBOT - TTOP) * 190 - 22
    x = TX + rng.uniform(-half, half)
    if all((x - a) ** 2 + (y - b) ** 2 > 40 ** 2 for a, b, _ in ORN): ORN.append((x, y, len(ORN) % 4))
ORN.sort(key=lambda o: -o[1])
OCOL = [(214, 60, 70), (247, 196, 70), (80, 140, 220), (240, 240, 245)]

def knots(t):
    if t < UNT0: return [v for a, v in KNOTS if t >= a][-1]
    return int(round(lerp(9, 0, ease((t - UNT0) / (UNT1 - UNT0)))))
def orns(t): return int(round(lerp(0, 24, ease((t - 19.0) / (LIT + 0.3 - 19.0)))))

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ENTER) / 2.0) * 0.5 + ease((t - LIT) / 0.8) * 0.5
    lit = ease((t - LIT) / 0.5)
    im.paste(vgrad(PW * SS, FL * SS, mix((44, 54, 88), (128, 88, 78), warm), mix((34, 42, 72), (100, 66, 58), warm)), (0, 0))
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((44, 40, 56), (120, 80, 58), warm), mix((24, 22, 32), (74, 48, 36), warm)), (0, FL * SS))
    d.rect([0, FL - 6, PW, FL + 4], mix((30, 34, 54), (84, 54, 42), warm))
    # floorboards
    for k in range(1, 6): d.line([(0, FL + k * 80), (PW, FL + k * 80)], mix((36, 34, 48), (100, 66, 48), warm), 2)
    # window with snow (left)
    wx, wy, ww, wh = 40, 130, 150, 300
    im.paste(vgrad(int(ww * SS), int(wh * SS), (18, 22, 46), (50, 58, 96)), (int(wx * SS), int(wy * SS)))
    for i in range(26):
        sx_ = wx + (i * 37 + math.sin(t + i) * 8) % ww; sy_ = wy + (i * 53 + t * 40) % wh
        d.cap(sx_, sy_, 2.5 + (i % 3), (235, 240, 255))
    d.rect([wx, wy + wh - 26, wx + ww, wy + wh], (230, 236, 246))  # snow on the sill outside
    d.rect([wx, wy, wx + ww, wy + wh], None, r=6, outline=mix((40, 48, 78), (120, 80, 60), warm), width=10)
    d.line([(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], mix((40, 48, 78), (120, 80, 60), warm), 7)
    # wall frames + a wreath
    S.frames_on_wall(d, [(560, 150, 110, 140, mix((40, 48, 78), (110, 74, 56), warm), mix((70, 86, 130), (196, 150, 120), warm)),
                         (690, 180, 80, 80, mix((40, 48, 78), (110, 74, 56), warm), mix((60, 74, 110), (170, 120, 96), warm))])
    # door (right) -> opens on the knock
    dx0, dx1, dy0 = 880, 1040, 300
    d.rect([dx0 - 12, dy0 - 12, dx1 + 12, FL + 4], mix((30, 34, 54), (90, 60, 46), warm))
    opn = ease((t - KNOCK - 0.3) / 0.5)
    if opn > 0:
        im.paste(vgrad(int((dx1 - dx0) * SS), int((FL - dy0) * SS), (24, 28, 52), (70, 74, 110)), (int(dx0 * SS), int(dy0 * SS)))
        for i in range(10): d.cap(dx0 + (i * 41) % (dx1 - dx0), dy0 + (i * 67 + t * 40) % (FL - dy0), 3, (235, 240, 255))
        G(dx0 + 40, dy0 + 40, 90, (90, 80, 50))
    dw = (dx1 - dx0) * (1 - 0.85 * opn)
    d.rect([dx0, dy0, dx0 + dw, FL], mix((70, 74, 104), (176, 120, 86), warm))
    if dw > 60:
        d.rect([dx0 + 20, dy0 + 30, dx0 + dw - 20, dy0 + 150], mix((60, 64, 94), (156, 104, 74), warm), r=6)
        d.cap(dx0 + dw - 26, 480, 8, (220, 190, 120))
        # wreath on the door
        cx = dx0 + dw / 2
        for j in range(14):
            a = j / 14 * 2 * math.pi; d.cap(cx + math.cos(a) * 34, 230 + 60 + math.sin(a) * 34, 15, (56, 110, 70))
        d.cap(cx, 290 + 36, 9, (214, 60, 70))
    # tree (bare -> decorated -> lit)
    d.rect([TX - 22, TBOT - 20, TX + 22, TBOT + 30], (100, 66, 44))
    d.rect([TX - 70, TBOT + 20, TX + 70, TBOT + 60], (180, 50, 60), r=10)
    for i, (y0, y1, hw) in enumerate(((TBOT - 150, TBOT + 10, 200), (TBOT - 280, TBOT - 100, 165), (TBOT - 400, TBOT - 230, 128), (TTOP, TBOT - 350, 92))):
        col = mix((34, 72, 60), (46, 112, 70), warm)
        d.poly([(TX, y0), (TX - hw, y1), (TX + hw, y1)], col)
        d.poly([(TX, y0), (TX + hw, y1), (TX + hw * 0.35, y1)], mix(col, (0, 0, 0), 0.18))
    # light garland on the tree once untangled
    if t >= UNT0 + 0.6:
        prog = ease((t - UNT0 - 0.6) / 1.8)
        rows = [(TTOP + 120, 70), (TTOP + 230, 110), (TTOP + 340, 145), (TTOP + 450, 180), (TTOP + 540, 200)]
        pts = []
        for j, (yy, hw) in enumerate(rows):
            a, b = (TX - hw, TX + hw) if j % 2 == 0 else (TX + hw, TX - hw)
            for q in range(9): pts.append((lerp(a, b, q / 8), yy + math.sin(q / 8 * math.pi) * 18))
        pts = pts[:max(2, int(len(pts) * prog))]
        d.line(pts, (40, 50, 40), 3)
        for j, (bx, by) in enumerate(pts[::2]):
            c = [(255, 90, 90), (255, 210, 90), (110, 200, 255), (140, 240, 150)][j % 4]
            tw = 0.75 + 0.25 * math.sin(t * 5 + j)
            d.cap(bx, by + 6, 7, mix((70, 70, 80), c, lit))
            if lit > 0: G(bx, by + 6, 34, tuple(int(v * 0.55 * lit * tw) for v in c))
    for i, (ox, oy, ci) in enumerate(ORN[:orns(t)]):
        d.cap(ox, oy, 12, OCOL[ci]); d.cap(ox - 4, oy - 4, 4, mix(OCOL[ci], (255, 255, 255), 0.6))
    # star
    star = mix((120, 110, 80), (255, 214, 90), lit)
    pts = [(TX + math.cos(math.radians(-90 + k * 36)) * (34 if k % 2 == 0 else 14), TTOP - 6 + math.sin(math.radians(-90 + k * 36)) * (34 if k % 2 == 0 else 14)) for k in range(10)]
    d.poly(pts, star)
    if lit > 0: G(TX, TTOP - 6, 120, tuple(int(v * lit) for v in (170, 130, 50))); G(TX, 480, 330, tuple(int(v * lit) for v in (90, 60, 30)))
    # open cardboard box
    bx0, by0 = 380, 790
    d.rect([bx0, by0, bx0 + 150, by0 + 100], (186, 140, 92), r=4)
    d.poly([(bx0, by0), (bx0 - 40, by0 - 30), (bx0 + 20, by0 - 30), (bx0 + 50, by0)], (206, 162, 110))
    d.poly([(bx0 + 150, by0), (bx0 + 190, by0 - 26), (bx0 + 130, by0 - 26), (bx0 + 100, by0)], (166, 122, 80))
    d.text((bx0 + 30, by0 + 34), 'XMAS', INTER('800', 26 * SS), (120, 80, 50))
    if t < 19.0:  # loose ornaments still in the box
        for j in range(4): d.cap(bx0 + 30 + j * 30, by0 - 4, 11, OCOL[j])
    # side table + lamp + phone
    d.rect([680, 600, 820, 616], mix((44, 50, 80), (120, 78, 56), warm), r=4)
    for lx in (692, 800): d.rect([lx, 616, lx + 14, 780], mix((40, 46, 72), (100, 64, 46), warm))
    lamp = max(warm, 0.15)
    d.rect([785, 470, 793, 600], (60, 50, 44)); d.poly([(750, 470), (828, 470), (812, 410), (766, 410)], mix((110, 104, 100), (255, 222, 160), lamp))
    G(789, 450, 200, tuple(int(v * lamp) for v in (170, 120, 50)))
    buzz = BUZZ <= t < BUZZ + 1.2; jit = math.sin(t * 90) * 3 if buzz else 0
    picked = t >= BUZZ + 1.0
    if not picked:
        d.rect([700 + jit, 588, 752 + jit, 600], (230, 240, 255) if t >= BUZZ else (40, 40, 50), r=4)
        if t >= BUZZ: G(726, 594, 60, (80, 110, 180))
    # ottoman + her
    d.rect([MX - 110, SY - 6, MX + 120, SY + 90], mix((86, 70, 110), (180, 96, 90), warm), r=24)
    d.rect([MX - 110, SY - 6, MX + 120, SY + 26], mix((100, 84, 126), (204, 116, 104), warm), r=18)
    if t < BUZZ: mood, tilt = 'sad', 0.12 + 0.04 * math.sin(t * 1.3)
    elif t < 15.0: mood, tilt = 'flat', 0.0
    elif t < 19.5: mood, tilt = 'smile', -0.05
    else: mood, tilt = 'laugh', 0.06 * math.sin(t * 12)
    hand = S.person(d, MX, SY, S0, None, 'sit', mood, None, ('bob', None), t, 1, 'phone' if (picked and t < ARRIVE) else 'lap', head_tilt=tilt)
    if picked and t < ARRIVE:
        d.rect([hand[0] - 24, hand[1] - 40, hand[0] + 24, hand[1] + 32], (230, 240, 255), r=8); G(hand[0], hand[1], 70, (60, 90, 150))
    # the knot of lights in her lap (shrinks as they untangle)
    kn = knots(t); rr = 26 + kn * 6
    lx, ly = MX + 20, SY - 40
    if t >= UNT0:  # strand from her lap up to the tree
        d.line([(lx, ly), (TX + 150, TBOT - 60), (TX + 120, TBOT - 130)], (40, 50, 40), 3)
    rr2 = np.random.default_rng(3)
    for j in range(int(6 + kn * 3) if kn else 0):
        a0 = rr2.uniform(0, 360); cx = lx + rr2.uniform(-0.4, 0.4) * rr; cy = ly + rr2.uniform(-0.4, 0.4) * rr
        r_ = rr2.uniform(0.4, 0.8) * rr
        d.arc([cx - r_, cy - r_ * 0.8, cx + r_, cy + r_ * 0.8], a0, a0 + 260, (30, 44, 34), 4)
    for j in range(int(5 + kn * 2.2) if kn else 0):
        a = j * 2.4; r_ = rr * (0.3 + 0.6 * ((j * 0.37) % 1))
        c = [(255, 90, 90), (255, 210, 90), (110, 200, 255), (140, 240, 150)][j % 4]
        d.cap(lx + math.cos(a) * r_, ly + math.sin(a) * r_ * 0.8, 6, mix((80, 80, 90), c, 0.55))
    # trailing loose strand from the box
    if t < UNT0: d.line([(bx0 + 40, by0 - 10), (bx0 + 90, by0 - 70), (lx - 30, ly + 30)], (30, 44, 34), 3)
    # friends walk in
    if t >= ENTER:
        k = ease((t - ENTER) / (ARRIVE - ENTER))
        f2x = lerp(1010, F2X, ease((t - ENTER - 0.35) / (ARRIVE - ENTER)))
        f1x = lerp(1060, F1X, k)
        walking = t < ARRIVE
        S.person(d, f2x, FY, FS, (196, 70, 74), 'walk', 'laugh' if t > LIT else 'smile', None, ('long', None), t if walking else 0.0, 5 if walking else 0.0, 'lap')
        hd = S.person(d, f1x, FY, FS, (80, 150, 96), 'walk', 'laugh' if 19.5 < t < 20.6 else 'smile', None, ('bun', None), t if walking else 0.0, 3 if walking else 0.0, 'umbrella')
        # cocoa mug in her raised hand
        d.rect([hd[0] - 16, hd[1] - 30, hd[0] + 16, hd[1] + 6], (240, 236, 230), r=6); d.arc([hd[0] + 8, hd[1] - 24, hd[0] + 28, hd[1] - 4], 270, 90, (240, 236, 230), 5)
        for q in range(2): d.line([(hd[0] - 6 + q * 12, hd[1] - 36 - (t * 20 + q * 10) % 26), (hd[0] - 10 + q * 12, hd[1] - 52 - (t * 20 + q * 10) % 26)], (255, 255, 255), 3)
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.2) / 0.4))
        S.notif(D(im), im, 220, 50, kk, 'Naomi', "is your tree up yet?? we're outside w/ cocoa")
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
    kn = knots(t); on = orns(t)
    kcol = (90, 220, 120) if (t >= UNT0 and kn == 0) else (247, 184, 58) if t >= UNT0 else (240, 80, 80)
    Lh = ('KNOTS IN THE LIGHTS', f'x{kn}', kcol, pulse([a for a, v in KNOTS[1:]] + [UNT1]), [kcol if i < kn else (50, 50, 60) for i in range(9)], 9)
    ocol = (90, 220, 120) if on else (150, 150, 160)
    R = ('ORNAMENTS ON THE TREE', f'x{on}', ocol, pulse([LIT + 0.3]), [(70, 170, 100) if i < on / 4 else (50, 50, 60) for i in range(6)], 6)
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
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else BUZZ - 0.1
        if tt <= T < end: bubble(im, MX + 40, BY, txt, T - tt, 'think', MX)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if not (tt <= T < end): continue
        if who == 'f1': bubble(im, F1X, BY + 60, txt, T - tt, 'co', F1X)
        elif who == 'f2': bubble(im, F2X - 60, BY + 60, txt, T - tt, 'co', F2X)
        else: bubble(im, MX + 40, BY + 60, txt, T - tt, 'say', MX)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('ME VS THE LIGHTS, ALONE?', (245, 245, 245), 0.2), ('9 KNOTS. NO TREE.', (240, 80, 80), 0.7),
                    ('TWO FRIENDS + COCOA?', (245, 245, 245), 1.6), ('TREE: LIT. HEART: FULL.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 60)
            L = ['“The light shines in the darkness,', 'and the darkness', 'hasn’t overcome it.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 780 + i * 86), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'JOHN 1:5'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1080), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, BUZZ), ('b', BUZZ, ENTER), ('c', ENTER, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
