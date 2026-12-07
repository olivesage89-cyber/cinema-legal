#!/usr/bin/env python3
"""Ice skating alone (Junko format): an outdoor city ice rink at night (string lights, big Christmas tree, snow).
She's ticking off her christmas bucket list alone: "I'VE SEEN THE OLYMPICS. I GOT THIS." -> falls x1 -> x3 -> x7,
a 6-year-old laps her twice -> "...I'LL JUST STAY DOWN HERE." -> "WHO EVEN SKATES ALONE?". A girl in purple wobbles up
and falls right next to her: "MIND IF I FALL NEXT TO YOU?" -> "...YOU'RE ALSO TERRIBLE AT THIS?" -> "SO BAD. WANNA BE
BAD TOGETHER?" -> arm in arm, still falling, now lapping the 6-year-old.
HUD: TIMES I FELL x0 -> x7 (-> TIMES WE FELL x12) + LAPS AROUND THE RINK x0 -> x2.
Punchline card, verse (Ecclesiastes 4:10, WEB). app: none (she skates up).
usage: python3 ice-rink.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

ENTER, ARRIVE, STAND, GO, PUNCH, VERSE, TOTAL = 11.6, 12.9, 17.8, 18.2, 24.0, 27.8, 32.8
FALLS = [(3.3, 1), (5.7, 3), (8.5, 7)]            # alone: time, counter value after
UP = [4.9, 7.2]                                    # she gets back up
TFALLS = [(ARRIVE, 8), (18.5, 10), (22.38, 12)]     # together: time, value
TDOWN = 0.75                                       # how long they stay down together
GY, S0, MX0, FX = 870, 160, 380, 700               # ice y for feet, size, her start x, friend fall x
ICE0 = 500
ZX, ZY, ZW = 110, 170, 860
V = 380                                            # together skating speed px/s
THINK = [(0.5, 'CHRISTMAS BUCKET LIST:\nICE SKATING.'), (2.0, "I'VE SEEN THE OLYMPICS.\nI GOT THIS."), (3.9, 'THE ICE IS\nWINNING.'),
         (6.2, 'A 6-YEAR-OLD JUST\nLAPPED ME. TWICE.'), (9.0, "...I'LL JUST\nSTAY DOWN HERE."), (10.3, 'WHO EVEN\nSKATES ALONE?')]
SAYS = [(ARRIVE + 0.3, 'MIND IF I FALL\nNEXT TO YOU?', 'co'), (14.6, "...YOU'RE ALSO\nTERRIBLE AT THIS?", 'me'),
        (16.2, 'SO BAD. WANNA BE\nBAD TOGETHER?', 'co'), (19.3, "OK OK OK.\nWE'RE DOING IT!!", 'me'), (20.05, '', 'none'),
        (21.4, "WE'RE LAPPING THE\n6-YEAR-OLD.", 'think'), (22.7, 'SAME TIME\nNEXT WEEK?', 'co')]
END_SAY = PUNCH - 0.2
def sx(x): return (x - ZX) * PW / ZW

def nfell(t):
    v = 0
    for a, n in FALLS + TFALLS:
        if t >= a: v = n
    return v

def moving_dist(t):
    """distance skated together since GO, pausing while they're down"""
    if t <= GO: return 0.0
    tt = t - GO
    for a, _ in TFALLS[1:]:
        if t > a: tt -= min(TDOWN, t - a)
    return tt * V

SPAN, C0 = 1320, 625
def pair_x(t):
    c = C0 + moving_dist(t) + 120
    return (c % SPAN) - 120, int(c // SPAN)        # center x, laps

def her_state(t):
    """alone phase: (x, sitting?)"""
    if t < 2.0: return MX0 + math.sin(t * 2) * 4, False
    if t < FALLS[0][0]: return MX0 + ease((t - 2.0) / 1.3) * 150, False
    if t < UP[0]: return MX0 + 150, True
    if t < FALLS[1][0]: return MX0 + 150 - ease((t - UP[0]) / 0.8) * 60, False
    if t < UP[1]: return MX0 + 90, True
    if t < FALLS[2][0]: return MX0 + 90 + ease((t - UP[1]) / 1.3) * 80, False
    return MX0 + 170, True

def skates(d, x, y, s, t, seed, sit=False):
    BL = (190, 196, 210); BO = (70, 66, 74)
    if sit:
        for sx_ in (-1, 1):
            k0 = x + sx_ * s * 0.13 + s * 0.05
            d.line([(k0 + s * 0.08, y + s * 0.86), (k0 + s * 0.44, y + s * 0.86)], BL, 5)
        return
    ph = t * 6 + seed
    for k in (0, 1):
        sw = math.sin(ph + k * math.pi) * s * 0.2
        fx, fy = x + sw, y - s * 0.06
        d.rect([fx - s * 0.13, fy - s * 0.04, fx + s * 0.13, fy + s * 0.1], BO, r=s * 0.05)
        d.line([(fx - s * 0.16, fy + s * 0.16), (fx + s * 0.16, fy + s * 0.16)], BL, 5)

def stars(d, x, y, k):
    if not (0 <= k < 1): return
    for j in range(6):
        a = j * math.pi / 3 + k * 2; r = 70 + 90 * k
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r * 0.5
        sz = 26 * (1 - k * 0.7)
        d.poly([(cx, cy - sz), (cx + sz * 0.35, cy - sz * 0.35), (cx + sz, cy), (cx + sz * 0.35, cy + sz * 0.35), (cx, cy + sz),
                (cx - sz * 0.35, cy + sz * 0.35), (cx - sz, cy), (cx - sz * 0.35, cy - sz * 0.35)], (255, 220, 110))

def sit_person(d, x, t, shirt, mood, hair, seed, arm='lap', tilt=0.0):
    y = GY - 0.22 * S0
    d.ell([x - 110, y - 30, x + 175, y + 0.9 * S0], (166, 190, 220))
    S.person(d, x, y, S0, shirt, 'sit', mood, None, hair, t, seed, arm, head_tilt=tilt)
    skates(d, x, y, S0, t, seed, sit=True)

def stand_person(d, x, t, shirt, mood, hair, seed, arm='lap', tilt=0.0, glide=0.45, s=S0, y=GY):
    d.ell([x - s * 0.5, y - 14, x + s * 0.5, y + 14], (176, 196, 220))
    S.person(d, x, y - s * 0.1, s, shirt, 'walk', mood, None, hair, t * glide, seed, arm, head_tilt=tilt)
    skates(d, x, y - s * 0.1, s, t * glide, seed)

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ARRIVE) / 3.0)
    im.paste(vgrad(PW * SS, ICE0 * SS, mix((22, 26, 58), (30, 28, 66), warm), mix((70, 62, 110), (96, 70, 112), warm)), (0, 0))
    for i in range(22):
        sx_, sy_ = (i * 211) % PW, 180 + (i * 67) % 120; tw = 0.5 + 0.5 * math.sin(t * 3 + i)
        d.cap(sx_, sy_, 1.4 + tw, (220, 220, 250))
    d.cap(880, 230, 34, (240, 236, 214)); G(880, 230, 110, (60, 60, 70))
    # city skyline
    for (bx, bw, top, bc) in ((0, 160, 250, (44, 44, 76)), (160, 120, 300, (52, 50, 84)), (280, 140, 210, (40, 42, 72)),
                              (640, 170, 270, (50, 48, 82)), (810, 120, 320, (44, 44, 76)), (930, 150, 240, (54, 50, 86))):
        d.rect([bx, top, bx + bw, ICE0 - 60], bc)
        for r_ in range(int((ICE0 - 110 - top) / 44)):
            for c_ in range(int((bw - 20) / 38)):
                if (r_ * 5 + c_ * 3 + bx) % 4 == 0: continue
                wx, wy = bx + 16 + c_ * 38, top + 22 + r_ * 44
                d.rect([wx, wy, wx + 18, wy + 24], (255, 210, 130), r=3); G(wx + 9, wy + 12, 20, (60, 44, 20))
    # big christmas tree (center back)
    tx = 540
    d.rect([tx - 16, 420, tx + 16, ICE0 - 40], (90, 60, 40))
    for i, (yt, wd) in enumerate(((190, 90), (250, 140), (320, 190), (390, 240))):
        d.poly([(tx, yt - 70), (tx + wd, yt + 50), (tx - wd, yt + 50)], (44, 110, 76) if i % 2 else (52, 124, 84))
    for j in range(26):
        bx_ = tx + math.sin(j * 2.4) * (20 + j * 7.5); by_ = 160 + j * 11
        tw = 0.6 + 0.4 * math.sin(t * 4 + j)
        col = ((255, 90, 90), (255, 210, 100), (120, 200, 255))[j % 3]
        d.cap(bx_, by_, 6, mix((60, 60, 60), col, tw)); G(bx_, by_, 18, tuple(int(c * 0.35 * tw) for c in col))
    d.poly([(tx, 92), (tx + 14, 120), (tx + 44, 122), (tx + 20, 140), (tx + 28, 170), (tx, 152), (tx - 28, 170), (tx - 20, 140), (tx - 44, 122), (tx - 14, 120)], (255, 220, 100))
    G(tx, 130, 90, (130, 110, 40))
    # back boards
    d.rect([0, ICE0 - 60, PW, ICE0], (236, 238, 244)); d.rect([0, ICE0 - 66, PW, ICE0 - 52], (200, 60, 64))
    for k in range(9): d.line([(k * 130 + 40, ICE0 - 52), (k * 130 + 40, ICE0)], (206, 210, 220), 3)
    d.rect([180, ICE0 - 46, 330, ICE0 - 12], (40, 110, 170), r=4); d.text((196, ICE0 - 44), 'SKATE RINK', INTER('800', 20 * SS), (250, 250, 250))
    # ice with reflections + scratches
    im.paste(vgrad(PW * SS, (PH - ICE0) * SS, (206, 222, 240), (168, 192, 222)), (0, ICE0 * SS))
    d.ell([tx - 130, ICE0 + 14, tx + 130, ICE0 + 70], (214, 232, 238))
    for k in range(14):
        cx, cy = (k * 173) % PW, ICE0 + 80 + (k * 97) % 480
        d.arc([cx - 140, cy - 30, cx + 140, cy + 30], 200 + k * 7, 320 + k * 5, (236, 244, 252), 3)
    # string lights from poles
    for px_ in (70, 1010): d.rect([px_ - 7, 140, px_ + 7, ICE0 - 60], (60, 60, 72))
    for (x0, x1, y0) in ((70, 540, 150), (540, 1010, 150)):
        pts = [(x0 + (x1 - x0) * k / 30, y0 + math.sin(k / 30 * math.pi) * 60) for k in range(31)]
        d.line(pts, (40, 36, 40), 2)
        for i in range(1, 30, 3):
            bx_, by_ = pts[i]; tw = 0.7 + 0.3 * math.sin(t * 4 + i + x0)
            d.cap(bx_, by_ + 8, 7, (255, int(222 * tw), int(140 * tw))); G(bx_, by_ + 8, 30, (int(150 * tw), int(110 * tw), int(50 * tw)))
    # the 6-year-old (red top) gliding past
    for (a, v, y) in ((5.9, 900, 580), (7.4, 900, 580)):
        kx = -150 + (t - a) * v
        if a <= t and kx < PW + 150: stand_person(d, kx, t, (214, 70, 70), 'laugh', ('bun', None), 9, 'link', glide=1.0, s=100, y=y)
    if t >= 17.0:
        stand_person(d, -100 + (t - 17.0) * 170, t, (214, 70, 70), 'smile', ('bun', None), 9, 'lap', glide=0.8, s=100, y=580)
    # people
    shake = 0
    if t < STAND:
        x, sit = her_state(t)
        if t < ENTER - 0.4 or not sit:
            if sit:
                mood = 'sad'
                tilt = 0.14 if t >= FALLS[2][0] + 0.4 else 0.05
            else:
                mood = 'smile' if t < FALLS[0][0] else 'flat'
                tilt = 0.14 * math.sin(t * 7) * (1 if 2.0 < t else 0.2)
        else:
            mood, tilt = 'sad', 0.14
        if t >= ARRIVE + 0.3: mood, tilt = ('flat' if t < 14.6 else 'smile' if t < 16.2 else 'laugh'), (-0.1 if t < 14.6 else 0.04)
        if sit: sit_person(d, x, t, None, mood, ('bob', None), 1, 'lap', tilt)
        else: stand_person(d, x, t, None, mood, ('bob', None), 1, 'lap', tilt)
        for a, _ in FALLS: stars(d, x + 30, GY - 140, (t - a) / 0.6)
        if t >= ENTER:
            if t < ARRIVE:
                k = ease((t - ENTER) / (ARRIVE - ENTER)); fx = lerp(1060, FX, k)
                stand_person(d, fx, t, (150, 100, 200), 'smile', ('long', None), 3, 'lap', 0.16 * math.sin(t * 9), glide=0.6)
            else:
                sit_person(d, FX, t, (150, 100, 200), 'laugh', ('long', None), 3, 'lap', 0.05 * math.sin(t * 6))
                stars(d, FX + 30, GY - 140, (t - ARRIVE) / 0.6)
    else:
        c, _ = pair_x(t)
        down = any(a <= t < a + TDOWN for a, _ in TFALLS[1:])
        if t < GO:   # standing up together
            c = C0
        for dx_, shirt, hair, seed in ((85, (150, 100, 200), ('long', None), 3), (-85, None, ('bob', None), 1)):
            if down: sit_person(d, c + dx_ * 1.4, t, shirt, 'laugh', hair, seed, 'lap', 0.06 * math.sin(t * 12 + seed))
            else: stand_person(d, c + dx_, t, shirt, 'laugh', hair, seed, 'link', 0.05 * math.sin(t * 10 + seed), glide=0.8 if t >= GO else 0)
        for a, _ in TFALLS[1:]: stars(d, c + 30, GY - 140, (t - a) / 0.6)
    # snow
    for i in range(90):
        rx = (i * 97 + math.sin(t + i) * 30 + t * 20) % PW; ry = (i * 61 + t * 70 * (1 + i % 3 * 0.3)) % PH
        d.cap(rx, ry, 2 + i % 3, (240, 244, 255))
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.5, 0, 255).astype(np.uint8))
    for a, _ in FALLS + TFALLS:
        if 0 <= t - a < 0.3: shake = math.sin((t - a) * 90) * 8 * (1 - (t - a) / 0.3)
    z = 1 + 0.04 * min(t, PUNCH) / PUNCH; cw = ZW / z; x0 = ZX + (ZW - cw) / 2; y0 = ZY + (ZW - cw) / 2 + shake
    im = im.crop((int(x0 * SS), int(y0 * SS), int((x0 + cw) * SS), int((y0 + cw) * SS))).resize((PW, PH), Image.LANCZOS)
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
    elif kind == 'co': fill, ol = (226, 206, 250), (70, 40, 110)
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
    n = nfell(t); together = t >= ARRIVE
    Lh = ('TIMES WE FELL' if together else 'TIMES I FELL', f'x{n}', (240, 80, 80) if n else (150, 150, 160),
          pulse([a for a, _ in FALLS + TFALLS]), [((150, 110, 220) if together and i >= 7 else (240, 80, 80)) if i < n else (50, 50, 60) for i in range(12)], 12)
    laps = pair_x(min(t, PUNCH))[1] if t >= GO else 0
    lapt = [GO + 0.01]
    for tt in np.arange(GO, PUNCH, 1 / FPS):
        if pair_x(tt)[1] > pair_x(tt - 1 / FPS)[1]: lapt.append(tt)
    R = ('LAPS AROUND THE RINK', f'x{laps}', (90, 220, 120) if laps else (150, 150, 160), pulse(lapt[1:]), [(70, 170, 100) if i < laps else (50, 50, 60) for i in range(3)], 3)
    for cx, (lab, val, col, pz, sq, nsq) in ((290, Lh), (790, R)):
        f = PIX(30)
        while d.textlength(lab, font=f) > 470: f = PIX(f.size - 1)
        tw = d.textlength(lab, font=f); d.text((cx - tw / 2, 200), lab, font=f, fill=(150, 150, 160))
        f = MONT(80 * pz); tw = d.textlength(val, font=f); d.text((cx - tw / 2, 245 - (pz - 1) * 40), val, font=f, fill=col)
        x0 = cx - (nsq * 24 - 6) / 2
        for i in range(nsq):
            x = x0 + i * 24; d.rounded_rectangle([x, 352, x + 18, 370], radius=4, fill=sq[i])
    d.line([(540, 210), (540, 370)], fill=(60, 60, 70), width=3)

def frame(T):
    im = Image.new('RGB', (W, H), (10, 10, 14))
    sc = room(min(T, PUNCH))
    fade = np.clip(np.linspace(5, 0, PH), 0, 1)[:, None] * np.ones((1, PW)); m = Image.fromarray((fade * 255).astype(np.uint8))
    im.paste(sc, (0, PY), m)
    hud(im, T)
    BY = PY + 105
    if T < STAND: her = sx(her_state(min(T, STAND))[0]); fr = sx(FX)
    else:
        c = pair_x(min(T, PUNCH))[0] if T >= GO else C0
        her, fr = sx(c - 85), sx(c + 85)
    for j, (tt, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else SAYS[0][0] - 0.1
        if tt <= T < end: bubble(im, her + 60, BY, txt, T - tt, 'think', her)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if not (tt <= T < end) or who == 'none': continue
        if who == 'co': bubble(im, fr, BY, txt, T - tt, 'co', fr)
        else: bubble(im, her + 60, BY, txt, T - tt, 'think' if who == 'think' else 'say', her)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('FALLING ALONE?', (245, 245, 245), 0.2), ('I JUST STAYED DOWN.', (240, 80, 80), 0.7),
                    ('FALLING WITH A FRIEND?', (245, 245, 245), 1.6), ('WE GOT UP 12 TIMES.', (190, 150, 250), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 56)
            L = ['“For if they fall, the one will', 'lift up his fellow; but woe to him', 'who is alone when he falls,', 'and doesn’t have another', 'to lift him up.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 690 + i * 80), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'ECCLESIASTES 4:10'; fr_ = INTER('700', 34); tw = d.textlength(r, font=fr_)
            d.text(((W - tw) / 2, 1120), r, font=fr_, fill=mix((8, 8, 12), (190, 150, 250), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, ENTER), ('b', ENTER, STAND), ('c', STAND, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
