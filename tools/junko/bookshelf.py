#!/usr/bin/env python3
"""Building the bookshelf alone (Junko format): sunny apartment living room in the afternoon, she sits on a cardboard box
in a pile of flat-pack panels holding the instructions ("'EASY ASSEMBLY.' 15 MINUTES." -> "WHY ARE THERE TWO LEFT SIDES??"
-> "STEP 4 IS A DRAWING OF A CONFUSED GUY." -> "I DON'T NEED HELP. I HAVE AN ALLEN KEY.").
KNOCK KNOCK -> friend from small group walks in with a drill: "YOU SAID 'ALMOST DONE' 3 HOURS AGO." -> "...ALSO IT'S
UPSIDE DOWN." -> "...IT'S MODERN." -> 20 MIN LATER the shelf flies together, books pop on -> "WAIT. IT'S A SHELF??"
HUD: ASSEMBLY TIME 15 MIN -> 1 HR -> 2 HRS -> 3 HRS -> 3H 20M + SCREWS LEFT OVER x0 -> x2 -> x5 -> x7 -> x1.
Punchline card, verse (Proverbs 27:17, WEB). app: none (friend just shows up).
usage: python3 bookshelf.py <outdir> [check t1,t2,..]  -> <outdir>/a.mp4..e.mp4 + list.txt (silent)."""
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

KNOCK, DOOR, ENTER, ARRIVE, FLY0, FLY1, PUNCH, VERSE, TOTAL = 11.2, 11.9, 12.1, 13.6, 19.6, 21.4, 23.8, 27.6, 31.2
THINK = [(0.5, '"EASY ASSEMBLY."\n15 MINUTES.'), (3.2, 'WHY ARE THERE\nTWO LEFT SIDES??'),
         (5.9, 'STEP 4 IS A DRAWING\nOF A CONFUSED GUY.'), (8.6, "I DON'T NEED HELP.\nI HAVE AN ALLEN KEY.")]
SAYS = [(ARRIVE + 0.1, 'YOU SAID "ALMOST DONE"\n3 HOURS AGO.', 'f1'), (16.0, '...ALSO IT\'S\nUPSIDE DOWN.', 'f1'),
        (17.9, "...IT'S MODERN.", 'me'), (FLY1 + 0.2, "WAIT.\nIT'S A SHELF??", 'me')]
END_SAY = PUNCH - 0.2
TIMEV = [(0, '15 MIN', 0.25), (3.2, '1 HR', 1), (5.9, '2 HRS', 2), (8.6, '3 HRS', 3)]
SCREW = [(0, 0), (3.4, 2), (6.1, 5), (8.8, 7)]
MX, SY, S0 = 520, 790, 170             # her x, seat y (top of the box), size
F1X, FY, FS = 250, 930, 165            # friend: x, feet y, size
FL = 700
# shelf panels: (len, thick, colour key) ; pile pose (cx, cy, angle deg) ; final pose
SIDE_C, SHELF_C = (214, 170, 120), (226, 186, 138)
PANELS = [  # final shelf: x 697..963, y 325..765
    ((440, 30), (895, 525, 76), (712, 545, 90)),     # left side (leaning on the wall)
    ((440, 30), (945, 540, 83), (948, 545, 90)),     # right side
    ((230, 24), (760, 868, 6), (830, 340, 0)),       # top
    ((230, 24), (880, 905, -5), (830, 470, 0)),      # shelf 1
    ((230, 24), (700, 940, 3), (830, 600, 0)),       # shelf 2
    ((230, 24), (950, 870, -12), (830, 752, 0)),     # bottom
]
SCREW_POS = [(660, 905), (790, 930), (1000, 915), (720, 975), (860, 960), (640, 950), (980, 960)]

def hud_time(t):
    if t >= FLY1: return '3H 20M', 3.33
    if t >= FLY0: return '3 HRS', 3
    v = [x for x in TIMEV if t >= x[0]][-1]; return v[1], v[2]
def screws(t):
    if t >= FLY1: return 1
    return [v for a, v in SCREW if t >= a][-1]

def panel(d, cx, cy, L, T, ang, col):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
    pts = [(cx + ux * sx * L / 2 + vx * sy * T / 2, cy + uy * sx * L / 2 + vy * sy * T / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d.poly(pts, (120, 88, 60))
    inner = [(cx + ux * sx * (L / 2 - 3) + vx * sy * (T / 2 - 3), cy + uy * sx * (L / 2 - 3) + vy * sy * (T / 2 - 3)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d.poly(inner, col)
    for k in (-0.35, 0.35):   # pre-drilled holes
        d.cap(cx + ux * k * L, cy + uy * k * L, 2.5, (110, 80, 54))

def room(t):
    im = Image.new('RGB', (PW * SS, PH * SS)); d = D(im)
    glow = Image.new('RGB', (PW * SS // 4, PH * SS // 4)); gd = ImageDraw.Draw(glow); k4 = SS / 4
    def G(x, y, r, c): gd.ellipse([(x - r) * k4, (y - r) * k4, (x + r) * k4, (y + r) * k4], fill=c)
    warm = ease((t - ENTER) / 2.0)
    # wall: muted sage -> warm honey once her friend is in
    im.paste(vgrad(PW * SS, FL * SS, mix((150, 160, 150), (236, 200, 150), warm), mix((122, 132, 124), (210, 170, 122), warm)), (0, 0))
    for xx in range(0, PW, 60): d.line([(xx, 0), (xx, FL)], mix((142, 152, 142), (226, 190, 142), warm), 3)   # wallpaper stripes
    im.paste(vgrad(PW * SS, (PH - FL) * SS, mix((150, 116, 84), (190, 140, 96), warm), mix((96, 72, 52), (130, 92, 62), warm)), (0, FL * SS))
    for i in range(7): d.line([(0, FL + 30 + i * 56), (PW, FL + 30 + i * 56)], mix((130, 98, 70), (168, 122, 82), warm), 3)   # floorboards
    d.rect([0, FL - 10, PW, FL + 6], mix((236, 232, 222), (250, 244, 232), warm))   # baseboard
    # window with afternoon sky
    S.window(d, 330, 110, 260, 300, (240, 236, 226), mix((150, 190, 220), (130, 186, 236), warm), mix((220, 226, 220), (255, 220, 170), warm), t, night=False, panel=im)
    for i, cx in enumerate((380, 520)):
        cx2 = cx + (t * 6 + i * 20) % 40
        for dx, rr in ((-20, 18), (0, 24), (22, 18)): d.cap(cx2 + dx, 170 + i * 50, rr, (250, 250, 248))
    d.rect([310, 96, 610, 112], (200, 190, 176), r=6)   # curtain rod
    d.rect([300, 100, 340, 440], (232, 150, 120), r=14); d.rect([580, 100, 620, 440], (232, 150, 120), r=14)
    if warm > 0:   # sun beam on the floor
        G(460, 300, 200, tuple(int(v * warm) for v in (70, 52, 20)))
    # door (left) opens for the friend
    opn = ease((t - DOOR) / 0.5) * (1 - ease((t - ARRIVE - 0.3) / 0.5))
    d.rect([40, 290, 230, FL], (60, 50, 44))   # doorway (hall)
    dw = 190 * (1 - 0.8 * opn)
    d.rect([40, 290, 40 + dw, FL], (246, 240, 230), r=4); d.rect([50, 300, 30 + dw, FL - 10], None, outline=(220, 212, 200), width=3)
    d.cap(40 + dw - 24, 500, 8, (200, 160, 70))
    d.rect([30, 280, 240, 292], (246, 240, 230))
    if KNOCK <= t < DOOR + 0.3:
        kk = ease((t - KNOCK) / 0.2)
        f = PIX(36 * SS * (0.7 + 0.3 * kk)); d.text((60, 200 + 6 * math.sin(t * 40)), 'KNOCK', f, (60, 50, 44)); d.text((110, 240 + 6 * math.sin(t * 40 + 1)), 'KNOCK', f, (60, 50, 44))
    # wall frames + clock above the shelf area
    S.frames_on_wall(d, [(690, 130, 110, 140, (110, 84, 64), (150, 190, 170)), (830, 160, 90, 90, (110, 84, 64), (230, 170, 120))])
    # big empty flat-pack box leaning on the wall
    d.poly([(620, FL), (660, 420), (720, 424), (690, FL)], (176, 132, 86)); d.poly([(620, FL), (660, 420), (668, 424), (630, FL)], (150, 110, 70))
    d.text((640, 520), 'BJÖRK', PIX(26 * SS), (110, 76, 46)) if False else None
    # rug
    d.ell([180, 860, 1000, 1060], mix((120, 130, 150), (200, 120, 100), warm))
    d.ell([220, 880, 960, 1040], None, outline=mix((150, 160, 176), (232, 160, 130), warm), width=6)
    # shelf panels: pile -> built
    k = ease((t - FLY0) / (FLY1 - FLY0))
    for i, ((L, T), p0, p1) in enumerate(PANELS):
        ki = ease(min(1, max(0, (k * 1.6 - i * 0.12))))
        wob = math.sin(t * 2 + i) * 1.5 if ki < 1 else 0
        cx, cy, ang = (lerp(a, b, ki) for a, b in zip(p0, p1))
        panel(d, cx, cy, L, T, ang + wob, SIDE_C if i < 2 else SHELF_C)
    if t >= FLY1:
        d.rect([727, 352, 933, 752], (196, 150, 104))   # back board shows between shelves
        for i, ((L, T), p0, p1) in enumerate(PANELS): panel(d, *p1[:2], L, T, p1[2], SIDE_C if i < 2 else SHELF_C)
        bk = ease((t - FLY1) / 0.6)
        books = [((736, 458), [(22, 90, (200, 80, 80)), (18, 78, (80, 130, 190)), (26, 98, (240, 200, 90)), (20, 84, (90, 160, 110)), (24, 92, (150, 110, 190)), (18, 80, (230, 140, 90))]),
                 ((736, 588), [(28, 100, (220, 220, 210)), (20, 84, (200, 120, 90)), (22, 94, (90, 140, 170))]),
                 ((736, 740), [(32, 110, (120, 90, 70)), (24, 90, (230, 150, 150)), (22, 98, (100, 150, 120)), (26, 104, (240, 210, 130)), (20, 88, (90, 120, 180))])]
        for (bx, by), row in books:
            x = bx
            for j, (bw, bh, bc) in enumerate(row):
                a = ease((t - FLY1 - j * 0.08) / 0.3)
                if a > 0: d.rect([x, by - bh * a, x + bw, by], bc, r=3)
                x += bw + 3
        # bible lying flat on the middle shelf + plant on top
        if bk > 0:
            d.rect([846, 566, 926, 588], (90, 60, 50), r=3); d.rect([846, 566, 926, 571], (220, 190, 120))
            S.plant(d, 880, 328, (220, 140, 100), (90, 160, 100), t)
    # the instruction booklet lying on the floor once she puts it down
    if t >= ARRIVE:
        d.poly([(330, 990), (430, 975), (440, 1040), (338, 1052)], (250, 250, 246)); d.line([(350, 1005), (420, 995)], (160, 160, 170), 3); d.cap(380, 1025, 10, None or (190, 190, 196))
    # screws on the floor
    for i in range(screws(t)):
        sx, sy = SCREW_POS[i] if t < FLY1 else (640, 930)
        d.rect([sx - 14, sy - 5, sx + 14, sy + 5], (70, 74, 84), r=4); d.rect([sx - 12, sy - 3, sx + 12, sy + 3], (170, 176, 186), r=3); d.cap(sx - 14, sy, 9, (70, 74, 84)); d.cap(sx - 14, sy, 7, (196, 200, 208))
    # her cardboard-box seat
    d.rect([MX - 110, SY - 6, MX + 110, SY + 190], (190, 146, 98), r=6); d.rect([MX - 110, SY - 6, MX + 110, SY + 18], (172, 128, 84), r=6)
    d.rect([MX - 14, SY - 6, MX + 14, SY + 190], (222, 196, 150)); d.text((MX - 90, SY + 60), 'THIS SIDE UP', INTER('800', 18 * SS), (120, 84, 50))
    d.poly([(MX + 40, SY + 110), (MX + 60, SY + 130), (MX + 80, SY + 110)], (120, 84, 50))
    if t < KNOCK: mood, tilt = 'sad', 0.12 + 0.04 * math.sin(t * 1.3)
    elif t < ARRIVE: mood, tilt = 'flat', -0.08
    elif t < FLY1: mood, tilt = ('smile', -0.04) if t < 17.9 else ('flat', 0.05)
    else: mood, tilt = 'laugh', 0.06 * math.sin(t * 12)
    holding = t < ARRIVE
    hand = S.person(d, MX, SY, S0, None, 'sit', mood, None, ('bob', None), t, 1, 'phone' if holding else 'lap', head_tilt=tilt)
    if holding:   # the instructions, held up (slowly turning)
        rot = math.sin(t * 0.9) * 6
        d.rect([hand[0] - 60, hand[1] - 50, hand[0] + 60, hand[1] + 34], (250, 250, 246), r=4)
        d.rect([hand[0] - 60, hand[1] - 50, hand[0] + 60, hand[1] + 34], None, r=4, outline=(170, 170, 176), width=2)
        d.cap(hand[0] - 30, hand[1] - 22, 9, (160, 160, 168)); d.line([(hand[0] - 30, hand[1] - 12), (hand[0] - 30, hand[1] + 10)], (160, 160, 168), 4)   # tiny confused guy
        d.text((hand[0] - 12, hand[1] - 40), '?', MONT(30 * SS), (160, 160, 168))
        d.rect([hand[0] + 10, hand[1] - 6 + rot * 0.3, hand[0] + 48, hand[1] + 16], (190, 190, 196), r=3)
    # friend walks in with a drill
    if t >= ENTER:
        kf = ease((t - ENTER) / (ARRIVE - ENTER)); fx = lerp(120, F1X, kf); walking = t < ARRIVE
        building = FLY0 - 0.2 <= t < FLY1
        laugh = t >= FLY1 or 16.0 <= t < 17.9
        hd = S.person(d, fx, FY, FS, (92, 150, 112), 'walk', 'laugh' if laugh else 'smile', None, ('bun', None), t if (walking or building) else 0.0, 3, 'umbrella')
        jit = math.sin(t * 60) * 2 if building else 0
        dx, dy = hd[0] + jit, hd[1]
        d.rect([dx - 10, dy - 6, dx + 12, dy + 40], (40, 40, 46), r=6)                 # handle
        d.rect([dx - 26, dy - 40, dx + 46, dy - 4], (250, 196, 60), r=10)            # body
        d.rect([dx + 44, dy - 30, dx + 70, dy - 16], (60, 60, 66), r=3); d.line([(dx + 70, dy - 23), (dx + 92, dy - 23)], (170, 170, 180), 4)   # chuck + bit
        d.rect([dx - 16, dy + 34, dx + 18, dy + 48], (40, 40, 46), r=4)                # battery
    # "20 MIN LATER" tag + build sparkles
    if FLY0 <= t < FLY1 + 0.6:
        a = ease((t - FLY0) / 0.2) * (1 - ease((t - FLY1 - 0.3) / 0.3))
        for i in range(10):
            ang = t * 7 + i * 0.63; r = 150 + 30 * math.sin(t * 9 + i)
            d.cap(830 + math.cos(ang) * r * 1.0, 545 + math.sin(ang) * r * 1.2, 5 * a, (255, 240, 180))
    gs = glow.filter(ImageFilter.GaussianBlur(12)).resize(im.size, Image.BILINEAR)
    im = Image.fromarray(np.clip(np.asarray(im, np.float32) + np.asarray(gs, np.float32) * 0.6, 0, 255).astype(np.uint8))
    im = im.resize((PW, PH), Image.LANCZOS)
    if FLY0 <= t < FLY1 + 0.6:
        a = ease((t - FLY0) / 0.2) * (1 - ease((t - FLY1 - 0.3) / 0.3))
        dd = ImageDraw.Draw(im); f = PIX(40); s = '20 MINUTES LATER...'; tw = dd.textlength(s, font=f)
        x0 = (PW - tw) / 2; dd.rounded_rectangle([x0 - 26, 26, x0 + tw + 26, 92], radius=30, fill=mix((210, 170, 122), (14, 14, 20), a))
        dd.text((x0, 36), s, font=f, fill=mix((210, 170, 122), (250, 250, 250), a))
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
    val, hrs = hud_time(t); done = t >= FLY1
    tcol = (90, 220, 120) if done else (240, 80, 80) if hrs >= 1 else (247, 184, 58)
    Lh = ('ASSEMBLY TIME', val, tcol, pulse([a for a, _, _ in TIMEV[1:]] + [FLY1]),
          [tcol if i < round(hrs / 3.33 * 9) else (50, 50, 60) for i in range(9)], 9)
    s = screws(t)
    scol = (247, 184, 58) if done else (240, 80, 80) if s else (150, 150, 160)
    R = ('SCREWS LEFT OVER', f'x{s}', scol, pulse([a for a, _ in SCREW[1:]] + [FLY1]),
         [scol if i < s else (50, 50, 60) for i in range(7)], 7)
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
        end = THINK[j + 1][0] - 0.1 if j + 1 < len(THINK) else KNOCK - 0.1
        if tt <= T < end: bubble(im, MX + 60, BY + 40, txt, T - tt, 'think', MX + 30)
    for j, (tt, txt, who) in enumerate(SAYS):
        end = SAYS[j + 1][0] - 0.1 if j + 1 < len(SAYS) else END_SAY
        if j == 2: end = FLY0 - 0.1
        if not (tt <= T < end): continue
        if who == 'f1': bubble(im, F1X + 130, BY + 40, txt, T - tt, 'co', F1X + 20)
        else: bubble(im, MX + 80, BY + 60, txt, T - tt, 'say', MX + 30)
    if T >= PUNCH:
        k = ease((T - PUNCH) / 0.5)
        im = Image.blend(im, Image.new('RGB', (W, H), (8, 8, 12)), 0.82 * k); d = ImageDraw.Draw(im)
        tv = T - PUNCH
        if T < VERSE:
            rows = [('ME VS THE INSTRUCTIONS?', (245, 245, 245), 0.2), ('3 HOURS. STILL A PILE.', (240, 80, 80), 0.7),
                    ('ONE FRIEND + A DRILL?', (245, 245, 245), 1.6), ('20 MIN. ONE SPARE SCREW.', (247, 184, 58), 2.1)]
            for i, (txt, col, st) in enumerate(rows):
                a = ease((tv - st) / 0.3)
                if a <= 0: continue
                fs = 72
                while d.textlength(txt, font=MONT(fs)) > 960: fs -= 2
                f = MONT(fs); tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 790 + i * 100 + (i >= 2) * 60 + (1 - a) * 20), txt, font=f, fill=mix((8, 8, 12), col, a))
        else:
            a = ease((T - VERSE) / 0.8); fv = ImageFont.truetype(f'{FD}/lora-latin-500-italic.ttf', 62)
            L = ['“Iron sharpens iron;', 'so a man sharpens', 'his friend’s countenance.”']
            for i, l in enumerate(L):
                tw = d.textlength(l, font=fv); d.text(((W - tw) / 2, 780 + i * 88), l, font=fv, fill=mix((8, 8, 12), (235, 235, 235), a))
            r = 'PROVERBS 27:17'; fr = INTER('700', 34); tw = d.textlength(r, font=fr)
            d.text(((W - tw) / 2, 1080), r, font=fr, fill=mix((8, 8, 12), (247, 184, 58), ease((T - VERSE - 0.6) / 0.6)))
    return np.asarray(im)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if CHECK:
        for s in CHECK.split(','): Image.fromarray(frame(float(s))).save(f'{OUT}/check_{s}.jpg', quality=88)
        sys.exit()
    segs = [('a', 0, KNOCK), ('b', KNOCK, ENTER), ('c', ENTER, PUNCH), ('d', PUNCH, VERSE), ('e', VERSE, TOTAL)]; parts = []
    for name, a, b in segs:
        tmp = f'{OUT}/{name}.tmp.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
        for fi in range(int(round((b - a) * FPS))): p.stdin.write(frame(a + fi / FPS).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, f'{OUT}/{name}.mp4'); parts.append(f'{name}.mp4')
    open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in parts)); print('parts', parts)
