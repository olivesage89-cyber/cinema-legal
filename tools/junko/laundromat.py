#!/usr/bin/env python3
"""Friday night at the laundromat, alone (Junko format): fluorescent laundromat at night, she sits on an orange plastic
chair staring at her dryer. The DRYER TIME keeps going up ("QUICK LAUNDRY RUN. 20 MINUTES, TOPS." -> "STILL DAMP.
+15 MINUTES." -> "WHERE DO SOCKS EVEN GO??" -> "FRIDAY NIGHT. JUST ME + THE DRYER.").
Phone buzzes: Ellie "wait are you at the laundromat on 5th?? i'm walking in lol" -> "...I AM." -> Ellie walks in with
her laundry basket: "FRIDAY NIGHT LAUNDRY CLUB??" -> "FOUND YOUR SOCKS. ONE WAS ON YOUR BACK." -> the dryer flies
from 41 min to DONE -> "WAIT. DONE ALREADY??"
HUD: DRYER TIME LEFT 12 -> 27 -> 41 MIN -> DONE + SOCKS MISSING x0 -> x3 -> x0.
Punchline card, verse (Proverbs 18:24, WEB). app: notif (Ellie).
usage: python3 laundromat.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

BUZZ, DOOR, ENTER, ARRIVE, SOCKS, FLY0, FLY1, PUNCH, VERSE, TOTAL = 12.6, 15.6, 15.9, 17.6, 19.6, 18.4, 21.2, 23.6, 27.4, 31.4
THINK = [(0.6, 'QUICK LAUNDRY RUN.\n20 MINUTES, TOPS.'), (3.6, 'STILL DAMP.\n+15 MINUTES.'),
         (6.6, 'WHERE DO SOCKS\nEVEN GO??'), (9.6, 'FRIDAY NIGHT.\nJUST ME + THE DRYER.')]
SAYS = [(15.2, '...I AM.', 'me'), (ARRIVE + 0.2, 'FRIDAY NIGHT\nLAUNDRY CLUB??', 'f1'),
        (SOCKS, 'FOUND YOUR SOCKS.\nONE WAS ON YOUR BACK.', 'f1'), (FLY1 + 0.2, 'WAIT. DONE\nALREADY??', 'me')]
END_SAY = PUNCH - 0.2
DRY = [(0, 12), (3.9, 27), (9.9, 41)]
SOX = [(0, 0), (6.9, 1), (7.9, 2), (8.9, 3)]
MX, SY, S0 = 640, 720, 170             # her x, seat y, size
F1X, FY, FS = 330, 905, 165            # friend: x, feet y, size
FL = 640
MACH = [430, 640, 850]                  # machine columns (x0), width 190
HERS = 2                                # her dryer = top row, right column

def dryer(t):
    if t < FLY0: return [v for a, v in DRY if t >= a][-1]
    return int(round(lerp(41, 0, ease((t - FLY0) / (FLY1 - FLY0)))))
def socks(t):
    if t >= SOCKS + 0.3: return 0
    return [v for a, v in SOX if t >= a][-1]

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ENTER) / 2.0)
    fl = 1.0 if t > 4 else (0.75 + 0.25 * (math.sin(t * 40) > -0.6))   # fluorescent flicker at the start
    # back wall: cool tiled teal -> warmer once Ellie is here
    im.paste(vgrad(PW * SS, FL * SS, mix((62, 96, 104), (120, 132, 112), warm), mix((44, 70, 80), (92, 100, 86), warm)), (0, 0))
    for yy in range(40, FL, 46): d.line([(390, yy), (PW, yy)], mix((54, 84, 92), (108, 118, 100), warm), 2)
    for xx in range(390, PW, 46): d.line([(xx, 30), (xx, FL)], mix((54, 84, 92), (108, 118, 100), warm), 2)
    # floor: checker linoleum
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((70, 74, 84), (124, 112, 96), warm), mix((40, 42, 52), (74, 64, 54), warm)), (0, FL * SS))
    for i in range(14):
        for j in range(6):
            if (i + j) % 2: d.rect([i * 80, FL + j * 70, i * 80 + 80, FL + j * 70 + 70], mix((60, 64, 76), (108, 96, 82), warm) if j < 3 else mix((36, 38, 48), (66, 58, 48), warm))
    d.rect([0, FL - 6, PW, FL + 4], mix((36, 52, 60), (80, 76, 64), warm))
    # ceiling fluorescent tubes
    d.rect([0, 0, PW, 30], (30, 34, 40))
    for x0 in (120, 470, 820):
        d.rect([x0, 18, x0 + 220, 34], mix((90, 90, 90), (236, 250, 246), fl), r=6); G(x0 + 110, 40, 150, tuple(int(v * fl) for v in (60, 80, 76)))
    # storefront: glass door + window (left), night street outside
    for (x0, x1) in ((30, 180), (200, 370)):
        im.paste(vgrad(int((x1 - x0) * SS), int((FL - 120) * SS), (14, 18, 38), (44, 50, 84)), (int(x0 * SS), int(120 * SS)))
    for i, (bx, bw, bh) in enumerate(((40, 60, 230), (110, 70, 160), (210, 80, 260), (300, 70, 190))):  # buildings across the street
        d.rect([bx, FL - 120 - bh, bx + bw, FL - 120], (26, 30, 54))
        for q in range(6):
            if (q * 7 + i * 3) % 4: d.rect([bx + 10 + (q % 2) * 28, FL - 110 - bh + 20 + (q // 2) * 46, bx + 26 + (q % 2) * 28, FL - 110 - bh + 40 + (q // 2) * 46], (240, 200, 110))
    d.rect([30, FL - 120, 370, FL], (30, 32, 44))  # sidewalk
    d.rect([330, 200, 336, FL - 120], (60, 60, 70)); d.cap(333, 196, 12, (255, 230, 160)); G(333, 200, 90, (110, 90, 40))
    # door slides open
    opn = ease((t - DOOR) / 0.5) * (1 - ease((t - ARRIVE - 0.4) / 0.5))
    dcol = mix((150, 170, 180), (190, 170, 140), warm)
    d.rect([30 + 120 * opn, 120, 180 + 120 * opn, FL], None, outline=dcol, width=8)
    d.rect([28, 112, 374, FL], None, outline=dcol, width=10); d.line([(190, 112), (190, FL)], dcol, 10)
    # neon OPEN sign in the window
    neon = (255, 90, 140); nb = 0.85 + 0.15 * math.sin(t * 7)
    d.rect([222, 150, 350, 206], None, r=14, outline=neon, width=4); d.text((236, 158), 'OPEN', MONT(36 * SS), neon)
    G(286, 178, 120, tuple(int(v * 0.5 * nb) for v in neon))
    d.text((40, 76), 'SUDS & DUDS 24H', PIX(30 * SS), (240, 220, 140))
    # machines: dryers on top, washers below
    for ci, x0 in enumerate(MACH):
        for row, (y0, y1) in enumerate(((300, 468), (472, FL))):
            mine = (ci == HERS and row == 0)
            body = mix((214, 220, 222), (236, 230, 216), warm); d.rect([x0, y0, x0 + 190, y1], body, r=8)
            d.rect([x0, y0, x0 + 190, y0 + 30], mix((180, 188, 192), (210, 200, 184), warm), r=8)
            cx, cy, r = x0 + 95, y0 + 98, 52
            d.cap(cx, cy, r + 10, (150, 156, 160)); d.cap(cx, cy, r, (34, 40, 54))
            spinning = mine and t < FLY1 or (ci == 1 and row == 1)
            if spinning:
                for q, col in enumerate(((200, 80, 90), (90, 140, 210), (240, 200, 90), (120, 180, 120))):
                    a = t * 5 + q * 1.6; d.ell([cx + math.cos(a) * 26 - 18, cy + math.sin(a) * 26 - 12, cx + math.cos(a) * 26 + 18, cy + math.sin(a) * 26 + 12], col)
            elif mine:  # done: clothes settled at the bottom
                for q, col in enumerate(((200, 80, 90), (90, 140, 210), (240, 200, 90))): d.ell([cx - 34 + q * 22, cy + 18, cx - 4 + q * 22, cy + 42], col)
            d.chord([cx - r, cy - r, cx + r, cy + r], 200, 260, (90, 100, 120))  # glass glint
            if row == 0:  # LED display
                d.rect([x0 + 120, y0 + 4, x0 + 180, y0 + 26], (20, 20, 24), r=4)
                if mine:
                    v = dryer(t); txt = 'DONE' if t >= FLY1 else f'{v:02d}'
                    col = (90, 230, 120) if t >= FLY1 else (255, 70, 60)
                    d.text((x0 + 126, y0 + 3), txt, PIX(20 * SS), col); G(x0 + 150, y0 + 15, 40, tuple(v // 3 for v in col))
                else: d.text((x0 + 132, y0 + 3), '--', PIX(20 * SS), (90, 40, 40))
            if ci == 0 and row == 1:  # out of order note
                d.rect([x0 + 40, y0 + 14, x0 + 150, y0 + 70], (250, 246, 200)); d.text((x0 + 50, y0 + 20), 'OUT OF', INTER('800', 20 * SS), (200, 50, 50)); d.text((x0 + 50, y0 + 44), 'ORDER :(', INTER('800', 20 * SS), (200, 50, 50))
    # wall clock + quarters sign above machines
    clk = 9 * 60 + 2 + (dryer(t) if t < FLY0 else 41 + (t - FLY0) * 4)   # roughly tracks the wait
    cx, cy = 980, 140; d.cap(cx, cy, 54, (240, 240, 236)); d.ell([cx - 54, cy - 54, cx + 54, cy + 54], None, outline=(60, 60, 70), width=5)
    mn = clk % 60; hr = (clk / 60) % 12
    d.line([(cx, cy), (cx + math.sin(hr / 12 * 2 * math.pi) * 28, cy - math.cos(hr / 12 * 2 * math.pi) * 28)], (40, 40, 50), 6)
    d.line([(cx, cy), (cx + math.sin(mn / 60 * 2 * math.pi) * 42, cy - math.cos(mn / 60 * 2 * math.pi) * 42)], (40, 40, 50), 4)
    d.rect([470, 90, 800, 220], (250, 248, 236), r=10); d.text((494, 104), 'DRYER  25¢ / 7 MIN', INTER('800', 26 * SS), (50, 60, 80))
    d.text((494, 150), 'PLEASE REMOVE', INTER('700', 22 * SS), (110, 110, 120)); d.text((494, 178), 'CLOTHES PROMPTLY', INTER('700', 22 * SS), (110, 110, 120))
    # row of orange plastic chairs
    for cx in (MX - 230, MX, MX + 230):
        cc = mix((214, 110, 60), (236, 130, 70), warm)
        d.rect([cx - 90, SY - 150, cx + 90, SY - 30], cc, r=24); d.rect([cx - 96, SY - 10, cx + 100, SY + 22], cc, r=12)
        for lx in (cx - 80, cx + 80): d.rect([lx - 5, SY + 22, lx + 5, SY + 190], (150, 150, 160))
    # her laundry basket on the floor
    bx, by = MX + 175, 850
    d.rect([bx - 70, by, bx + 70, by + 70], (110, 170, 220), r=12)
    for q in range(5): d.rect([bx - 58 + q * 26, by + 14, bx - 46 + q * 26, by + 56], (80, 140, 190), r=4)
    for q, col in enumerate(((240, 240, 236), (220, 120, 120), (240, 210, 120))): d.ell([bx - 66 + q * 40, by - 22, bx - 14 + q * 40, by + 12], col)
    # her phone on the chair beside her
    buzz = BUZZ <= t < BUZZ + 1.2; jit = math.sin(t * 90) * 3 if buzz else 0
    picked = t >= BUZZ + 1.0
    if not picked:
        d.rect([MX + 196 + jit, SY - 22, MX + 248 + jit, SY - 10], (230, 240, 255) if t >= BUZZ else (40, 40, 50), r=4)
        if t >= BUZZ: G(MX + 222, SY - 16, 60, (80, 110, 180))
    if t < BUZZ: mood, tilt = 'sad', 0.12 + 0.04 * math.sin(t * 1.3)
    elif t < 15.2: mood, tilt = 'flat', 0.0
    elif t < SOCKS: mood, tilt = 'smile', -0.05
    else: mood, tilt = 'laugh', 0.06 * math.sin(t * 12)
    hand = S.person(d, MX, SY, S0, None, 'sit', mood, None, ('bob', None), t, 1, 'phone' if (picked and t < ARRIVE) else 'lap', head_tilt=tilt)
    if picked and t < ARRIVE:
        d.rect([hand[0] - 24, hand[1] - 40, hand[0] + 24, hand[1] + 32], (230, 240, 255), r=8); G(hand[0], hand[1], 70, (60, 90, 150))
    # Ellie walks in
    if t >= ENTER:
        k = ease((t - ENTER) / (ARRIVE - ENTER)); fx = lerp(40, F1X, k); walking = t < ARRIVE
        hold = t >= SOCKS - 0.2
        hd = S.person(d, fx, FY, FS, (140, 96, 196), 'walk', 'laugh' if t >= SOCKS else 'smile', None, ('long', None), t if walking else 0.0, 3 if walking else 0.0, 'umbrella' if hold else 'lap')
        if hold:  # holding up the socks
            for q, col in enumerate(((240, 240, 236), (230, 120, 140), (120, 170, 230))):
                sx = hd[0] - 30 + q * 26; d.rect([sx, hd[1] - 54, sx + 18, hd[1] + 4], col, r=7); d.rect([sx, hd[1] - 6, sx + 30, hd[1] + 10], col, r=7)
            d.rect([fx - 160, FY - 70, fx - 40, FY], (240, 180, 200), r=12)  # her basket set down
        else:  # basket in front of her
            d.rect([fx - 80, FY - 230, fx + 80, FY - 160], (240, 180, 200), r=12)
            for q in range(5): d.rect([fx - 68 + q * 28, FY - 218, fx - 56 + q * 28, FY - 172], (220, 150, 175), r=4)
            for q, col in enumerate(((250, 250, 246), (130, 180, 140), (240, 210, 120))): d.ell([fx - 74 + q * 46, FY - 254, fx - 18 + q * 46, FY - 220], col)
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))
    if t >= BUZZ:
        kk = ease((t - BUZZ) / 0.4) * (1 - ease((t - BUZZ - 2.2) / 0.4))
        S.notif(D(im), im, 220, 50, kk, 'Ellie', "laundromat on 5th rn?? i'm walking in")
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
    v = dryer(t); done = t >= FLY1
    dcol = (90, 220, 120) if done else (247, 184, 58) if t >= FLY0 else (240, 80, 80)
    Lh = ('DRYER TIME LEFT', 'DONE' if done else f'{v} MIN', dcol, pulse([a for a, _ in DRY[1:]] + [FLY1]),
          [dcol if i < round(v / 41 * 9) else (50, 50, 60) for i in range(9)] if not done else [dcol] * 9, 9)
    s = socks(t); found = t >= SOCKS + 0.3
    scol = (90, 220, 120) if found else (240, 80, 80) if s else (150, 150, 160)
    R = ('SOCKS MISSING', f'x{s}', scol, pulse([a for a, _ in SOX[1:]] + [SOCKS + 0.3]),
         [(70, 170, 100) for _ in range(3)] if found else [(240, 80, 80) if i < s else (50, 50, 60) for i in range(3)], 3)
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
        if tt <= T < end: bubble(im, MX + 40, BY + 30, txt, T - tt, 'think', MX)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if not (tt <= T < end): continue
        if who == 'f1': bubble(im, F1X + 60, BY + 40, txt, T - tt, 'co', F1X)
        else: bubble(im, MX + 60, BY + 60, txt, T - tt, 'say', MX)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('LAUNDRY NIGHT, ALONE?', (245, 245, 245), 0.2), ('41 MIN. FELT LIKE 3 HOURS.', (240, 80, 80), 0.7),
                    ('ONE FRIEND IN THE NEXT CHAIR?', (245, 245, 245), 1.6), ('41 MIN. FELT LIKE 3 MIN.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 60)
            L = ['“A man of many companions', 'may be ruined, but there is', 'a friend who sticks', 'closer than a brother.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 740 + i * 86), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PROVERBS 18:24'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1120), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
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
