#!/usr/bin/env python3
"""Bus stop in the rain (Junko format): a city street at rainy dusk. She sits alone on a bus-stop bench, no umbrella
("IT SAID 0% RAIN."). The bus sign keeps getting worse (4 MIN -> 9 MIN -> 15 MIN -> DELAYED) and three cars splash
her. A friend from small group (yellow raincoat) walks up with an umbrella: "WAIT... ARE YOU FROM SMALL GROUP??" ->
"HI. I'M A PUDDLE NOW." -> "I LIVE 2 BLOCKS AWAY. SOUP?" -> they walk off under one umbrella -> the bus finally pulls
in behind them ("...OH NOW IT COMES.").
HUD: BUS ARRIVES IN 4 MIN -> DELAYED -> NOW + TIMES SPLASHED x0 -> x3 (-> PEOPLE UNDER ONE UMBRELLA x2).
Punchline card, verse (Psalm 46:1, WEB). app: none (friend just walks up).
usage: python3 bus-stop-rain.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

ENTER, ARRIVE, WALK, BUS0, BUS1, PUNCH, VERSE, TOTAL = 11.0, 13.0, 19.6, 20.4, 21.8, 22.8, 26.8, 30.8
SPLASH = [3.0, 5.9, 8.5]
BUSV = [(0, '4 MIN'), (3.9, '9 MIN'), (6.9, '15 MIN'), (9.4, 'DELAYED'), (BUS1, 'NOW.')]
MX, FX, SY, S0, BX = 560, 330, 860, 160, 580          # her x, friend x, seat y, size, bench x
ROAD0, ROAD1 = 520, 700                                # road band (cars), curb at ROAD1
THINK = [(0.6, 'IT SAID\n0% RAIN.'), (3.4, 'COOL.\nCOOL COOL COOL.'), (6.3, 'I LIVE HERE NOW.\nTHIS IS MY BENCH.')]
SAYS = [(9.6, '...DELAYED???', 'me'), (ARRIVE + 0.2, 'WAIT... ARE YOU FROM\nSMALL GROUP??', 'co'), (15.0, "HI. I'M A\nPUDDLE NOW.", 'me'),
        (16.8, 'I LIVE 2 BLOCKS\nAWAY. SOUP?', 'co'), (18.4, 'THE BUS CAN\nTAKE ITS TIME.', 'think'), (BUS1 - 0.2, '...OH NOW\nIT COMES.', 'think')]
END_SAY = PUNCH - 0.2
ZX, ZY, ZW = 110, 170, 860
def sx(x): return (x - ZX) * PW / ZW
def walkdx(t): return max(0, t - WALK) * 110

def bus_label(t): return [v for (a, v) in BUSV if t >= a][-1]
def nspl(t): return sum(1 for a in SPLASH if t >= a + 0.15)

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ARRIVE) / 3.0)
    # rainy dusk sky
    im.paste(vgrad(PW * SS, ROAD0 * SS, mix((58, 66, 96), (74, 70, 104), warm), mix((150, 120, 136), (196, 140, 130), warm)), (0, 0))
    for i, (cx, cy) in enumerate(((160, 90), (520, 60), (880, 110))):
        cx2 = cx + (t * 6 * (1 + i * 0.4)) % 50
        for dx, rr in ((-60, 44), (0, 60), (60, 46)): d.cap(cx2 + dx, cy, rr, (88, 94, 120))
    # buildings across the street
    for (bx, bw, top, bc) in ((0, 170, 170, (74, 70, 92)), (170, 200, 240, (96, 82, 96)), (370, 150, 130, (66, 64, 86)),
                              (520, 230, 200, (104, 86, 92)), (750, 150, 150, (80, 74, 96)), (900, 180, 220, (92, 80, 98))):
        d.rect([bx, top, bx + bw, ROAD0 - 30], bc)
        d.rect([bx, top, bx + bw, top + 10], mix(bc, (0, 0, 0), 0.2))
        for r_ in range(int((ROAD0 - 140 - top) / 56)):
            for c_ in range(int((bw - 20) / 46)):
                lit = (r_ * 7 + c_ * 3 + bx) % 5 != 0
                wx, wy = bx + 20 + c_ * 46, top + 28 + r_ * 56
                d.rect([wx, wy, wx + 24, wy + 32], (255, 210, 130) if lit else (60, 60, 80), r=3)
                if lit: G(wx + 12, wy + 16, 26, (70, 50, 20))
    # bakery storefront with awning (warm)
    d.rect([540, ROAD0 - 150, 740, ROAD0 - 30], (255, 214, 150)); G(640, ROAD0 - 90, 120, (130, 90, 40))
    for k in range(5): d.rect([530 + k * 44, ROAD0 - 186, 574 + k * 44, ROAD0 - 150], (196, 80, 72) if k % 2 == 0 else (246, 236, 226))
    d.rect([690, ROAD0 - 110, 730, ROAD0 - 30], (176, 110, 70)); d.line([(550, ROAD0 - 100), (680, ROAD0 - 100)], (220, 170, 110), 3)
    for k in range(3): d.cap(580 + k * 40, ROAD0 - 50, 13, (214, 150, 86))
    d.text((585, ROAD0 - 140), 'BAKERY', INTER('800', 24 * SS), (120, 60, 40))
    d.rect([0, ROAD0 - 30, PW, ROAD0], (110, 106, 120))                  # far sidewalk
    # wet road with reflections
    im.paste(vgrad(PW * SS, (ROAD1 - ROAD0) * SS, (52, 54, 70), (40, 42, 56)), (0, ROAD0 * SS))
    for k in range(8): d.rect([k * 150 + 20, 616, k * 150 + 100, 624], (200, 196, 170))   # lane dashes
    for rx in (90, 300, 640, 960): d.rect([rx - 6, ROAD0 + 6, rx + 6, ROAD0 + 80], (120, 110, 100))  # reflections
    # cars (each splash) + the bus at the end
    for i, ts in enumerate(SPLASH):
        x = MX + (t - ts) * 1500
        if -300 < x < PW + 300:
            col = ((70, 110, 170), (180, 70, 70), (230, 230, 236))[i]
            d.rect([x - 150, 590, x + 150, 676], col, r=26); d.rect([x - 80, 536, x + 70, 600], col, r=22)
            d.rect([x - 66, 548, x - 10, 594], (150, 170, 196), r=8); d.rect([x, 548, x + 56, 594], (150, 170, 196), r=8)
            for wx in (x - 90, x + 90): d.cap(wx, 676, 28, (30, 30, 36)); d.cap(wx, 676, 12, (120, 120, 130))
            d.cap(x + 146, 618, 12, (255, 246, 200)); G(x + 230, 630, 110, (150, 140, 90))
            d.rect([x - 154, 606, x - 142, 626], (230, 60, 60), r=3)
    if t >= BUS0:
        x = lerp(-420, BX + 80, ease((t - BUS0) / (BUS1 - BUS0)))
        d.rect([x - 330, 360, x + 330, 680], (236, 190, 60), r=30); d.rect([x - 330, 600, x + 330, 620], (60, 120, 160))
        for k in range(5): d.rect([x - 300 + k * 118, 396, x - 210 + k * 118, 480], (150, 176, 200), r=8)
        d.rect([x + 300, 396, x + 326, 560], (150, 176, 200), r=6)
        d.rect([x + 150, 260 + 120, x + 300, 380], (40, 40, 48), r=4)
        d.rect([x - 300, 368, x - 120, 392], (30, 30, 36), r=4); d.text((x - 290, 368), '12  DOWNTOWN', INTER('700', 18 * SS), (255, 170, 60))
        for wx in (x - 210, x + 210): d.cap(wx, 680, 34, (30, 30, 36)); d.cap(wx, 680, 14, (120, 120, 130))
        d.cap(x + 322, 640, 14, (255, 246, 200)); G(x + 400, 640, 130, (150, 140, 90))
    # curb + near sidewalk
    d.rect([0, ROAD1, PW, ROAD1 + 16], (150, 146, 156))
    im.paste(vgrad(PW * SS, (PH - ROAD1 - 16) * SS, (118, 116, 130), (92, 90, 104)), (0, (ROAD1 + 16) * SS))
    for k in range(8): d.line([(k * 150, ROAD1 + 16), (k * 150 - 120, PH)], (104, 102, 116), 3)
    # puddles with ripples
    for (px, py, pw) in ((200, 1010, 150), (820, 990, 120), (480, 1050, 100)):
        d.ell([px - pw, py - 18, px + pw, py + 18], (78, 84, 110))
        for j in range(2):
            ph_ = (t * 1.3 + j * 0.5 + px * 0.01) % 1; rx = px + (j * 2 - 1) * pw * 0.4
            d.ell([rx - 34 * ph_, py - 7 * ph_, rx + 34 * ph_, py + 7 * ph_], None, outline=(150, 156, 186), width=2)
    # street lamp (left)
    d.rect([96, 260, 108, ROAD1 + 30], (54, 54, 64)); d.rect([80, 240, 150, 262], (54, 54, 64), r=6)
    d.cap(130, 270, 14, (255, 236, 180)); G(130, 300, 170, (140, 110, 60))
    # bus stop sign (right of bench)
    sxp = 860
    d.rect([sxp - 6, 420, sxp + 6, 990], (70, 70, 80)); d.rect([sxp - 60, 400, sxp + 60, 520], (40, 110, 170), r=12)
    d.cap(sxp, 440, 24, (250, 250, 250)); d.text((sxp - 17, 428), 'BUS', INTER('800', 14 * SS), (40, 110, 170))
    d.text((sxp - 22, 470), '12', INTER('800', 34 * SS), (250, 250, 250))
    # bench back + legs
    d.rect([BX - 230, SY - 210, BX + 230, SY - 190], (70, 110, 92), r=8); d.rect([BX - 230, SY - 170, BX + 230, SY - 150], (70, 110, 92), r=8)
    for lx in (BX - 200, BX + 200): d.rect([lx - 8, SY - 210, lx + 8, SY - 20], (50, 54, 60))
    d.rect([BX - 250, SY - 26, BX + 250, SY - 6], (82, 124, 104), r=8)
    for lx in (BX - 220, BX + 210): d.rect([lx, SY - 6, lx + 12, SY + 120], (50, 54, 60))
    # people
    dx = walkdx(t)
    shelter = None
    if t < WALK:
        if t < ENTER: mood, tilt = 'sad', 0.14 + 0.03 * math.sin(t * 1.3)
        elif t < ARRIVE: mood, tilt = 'sad', 0.1
        elif t < 15.0: mood, tilt = 'flat', -0.12 + 0.16 * math.sin((t - ARRIVE) * 26) * max(0, 1 - (t - ARRIVE) / 0.6)
        elif t < 18.4: mood, tilt = 'smile', 0.04
        else: mood, tilt = 'laugh', 0.07 * math.sin(t * 14)
        shiver = 0
        for ts in SPLASH:
            if ts + 0.1 <= t < ts + 0.9: shiver = math.sin(t * 60) * 4 * (1 - (t - ts - 0.1) / 0.8)
        S.person(d, MX + shiver, SY, S0, None, 'sit', mood, None, ('bob', None), t, 1, 'lap', head_tilt=tilt)
        if t < ARRIVE:   # drips falling from her after splashes
            for j in range(min(nspl(t) * 2, 6)):
                dy = ((t * 1.6 + j * 0.37) % 1) * 160
                d.cap(MX - 50 + j * 22, SY - 160 + dy, 4, (170, 200, 240))
    if t >= ENTER:
        if t < ARRIVE:
            k = ease((t - ENTER) / (ARRIVE - ENTER)); fx = lerp(-140, FX, k); tt, sd = t, 3
        elif t < WALK: fx, tt, sd = FX, 0.0, 0.0
        else: fx, tt, sd = FX + dx, t, 3
        hd = S.person(d, fx, SY + 128, S0, (247, 200, 64), 'walk', 'smile' if t < 16.8 else 'laugh', None, ('bun', None), tt, sd, 'umbrella')
        if t >= WALK:
            S.person(d, MX + 30 + dx, SY + 128, S0, None, 'walk', 'laugh', None, ('bob', None), t, 0, 'lap')
        # umbrella: tilted over both once she's there
        cx = hd[0] + (lerp(0, 120, ease((t - ARRIVE + 0.4) / 0.6)) if t >= ARRIVE - 0.4 else 0)
        top = hd[1] - 305
        d.line([hd, (cx, top + 40)], (40, 40, 50), 5)
        rad = 220
        d.pie([cx - rad, top, cx + rad, top + 160], 180, 360, (214, 70, 90))
        for j in range(1, 4): d.line([(cx, top), (cx - rad + j * rad / 2, top + 80)], (180, 50, 70), 3)
        for j in range(4): d.chord([cx - rad + j * rad / 2, top + 64, cx - rad + (j + 1) * rad / 2, top + 96], 0, 180, (214, 70, 90))
        d.cap(cx, top - 4, 7, (40, 40, 50))
        shelter = (cx - rad, top + 80, cx + rad)
    # splashes (spray arcs over her from the curb)
    for ts in SPLASH:
        dt = t - ts
        if 0 <= dt < 0.7:
            for j in range(60):
                v = 620 + (j * 37) % 260; spread = ((j * 53) % 100) / 100
                x = MX - 200 + spread * 330 + (j % 7 - 3) * 30 * dt
                y = ROAD1 - v * dt + 1300 * dt * dt
                d.cap(x, y, max(1, 10 - dt * 10), (200, 222, 250))
    # rain (blocked under the umbrella)
    for i in range(150):
        rx = (i * 97 + t * 120) % (PW + 60) - 30; ry = (i * 61 + t * 900) % PH
        if shelter and shelter[0] < rx < shelter[2] and ry > shelter[1]: continue
        d.line([(rx, ry), (rx - 6, ry + 26)], (190, 200, 226), 2)
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.5, 0, 255).astype(np.uint8))
    z = 1 + 0.04 * min(t, PUNCH) / PUNCH; cw = ZW / z; x0 = ZX + (ZW - cw) / 2; y0 = ZY + (ZW - cw) / 2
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
    bl = bus_label(t)
    bcol = (90, 220, 120) if bl == 'NOW.' else (240, 80, 80) if bl == 'DELAYED' else (247, 184, 58)
    nb = [i for i, (a, v) in enumerate(BUSV) if t >= a][-1]
    Lh = ('BUS IS HERE' if bl == 'NOW.' else 'BUS ARRIVES IN', bl, bcol, pulse([a for a, v in BUSV[1:]]), [bcol if i <= nb else (50, 50, 60) for i in range(5)], 5)
    if t < ARRIVE:
        n = nspl(t)
        R = ('TIMES SPLASHED', f'x{n}', (240, 80, 80) if n else (150, 150, 160), pulse([a + 0.15 for a in SPLASH]), [(110, 170, 240) if i < n else (50, 50, 60) for i in range(3)], 3)
    else:
        R = ('PEOPLE UNDER ONE UMBRELLA', 'x2', (90, 220, 120), pulse([ARRIVE]), [(70, 170, 100)] * 2, 2)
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
    BY = PY + 105
    her = sx(MX + 30 + walkdx(T)) if T >= WALK else sx(MX)
    for j, (tt, txt) in enumerate(THINK):
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else SAYS[0][0] - 0.1
        if tt <= T < end: bubble(im, her + 60, BY, txt, T - tt, 'think', her)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if not (tt <= T < end): continue
        if who == 'co': bubble(im, sx(FX) + 60, BY, txt, T - tt, 'co', sx(FX))
        else: bubble(im, her + 60, BY + (60 if '\n' not in txt else 0), txt, T - tt, 'think' if who == 'think' else 'say', her)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('THE BUS?', (245, 245, 245), 0.2), ('"DELAYED."', (240, 80, 80), 0.7),
                    ('MY FRIEND + AN UMBRELLA?', (245, 245, 245), 1.6), ('RIGHT ON TIME.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 60)
            L = ['“God is our refuge and strength,', 'a very present help', 'in trouble.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 780 + i * 86), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PSALM 46:1'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1080), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, ENTER), ('b', ENTER, WALK), ('c', WALK, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
