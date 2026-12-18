#!/usr/bin/env python3
"""Black-and-white 'God light' faith animation (veriternal-style), drawn fully in code.
  python3 glow.py out.mp4 [frames_dir_check]
Story: 3am, a faceless figure hunched over a glowing phone -> empty -> a sun (God's light)
rises, a beam finds them, they stand and reach up -> "GOD" -> "was there the whole time."
"""
import math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 720, 1280, 30, 15.0
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
if not os.path.exists(BOLD):
    BOLD = os.path.join(HERE, '..', 'hearth-bible-q', 'assets', 'Inter-Bold.otf')
FB = lambda s: ImageFont.truetype(BOLD, s)

def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a))

# ---------- static background (drawn once) ----------
def background():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(-1, 1, W)[None, :]
    floor_y = 0.70
    sky = 6 + 10 * np.exp(-((y - 0.3) ** 2) / 0.08)
    floor = np.where(y > floor_y, 22 + 30 * np.exp(-((y - floor_y) * 9) ** 2) * np.exp(-(x ** 2) / 0.6), 0)
    horizon = 14 * np.exp(-((y - floor_y) / 0.006) ** 2) * np.exp(-(x ** 2) / 0.9)
    v = sky + floor + horizon
    v *= 1 - 0.55 * (x ** 2) * 0.7
    return np.clip(v, 0, 255).astype(np.float32)
BG = background()

# ---------- sprites ----------
def sphere(r, light=(-0.35, -0.55), base=235):
    n = 2 * r; yy, xx = np.mgrid[0:n, 0:n]
    dx, dy = (xx - r + .5) / r, (yy - r + .5) / r; d2 = dx * dx + dy * dy
    inside = d2 <= 1; z = np.sqrt(np.clip(1 - d2, 0, 1))
    lx, ly = light; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
    shade = np.clip(dx * lx + dy * ly + z * lz, 0, 1)
    val = 70 + (base - 70) * shade ** 0.8 + 20 * z
    a = np.clip((1 - d2) * r, 0, 1) * inside
    return np.clip(val, 0, 255), a

def body(w, h, light=-0.35):
    yy, xx = np.mgrid[0:h, 0:w]
    u = (xx - w / 2) / (w / 2); v = yy / h
    halfw = 0.55 + 0.45 * np.sqrt(np.clip(v * 1.6, 0, 1))      # rounded shoulders, wider at bottom
    top = (v < 0.25) & (np.abs(u) > halfw)
    inside = (np.abs(u) <= halfw) & ~top
    edge = np.clip((halfw - np.abs(u)) * w * .5, 0, 1)
    z = np.sqrt(np.clip(1 - (u / np.maximum(halfw, 1e-3)) ** 2, 0, 1))
    shade = np.clip(u * light + z * 0.9, 0, 1)
    val = 60 + 175 * shade ** 0.9 - 50 * v ** 2
    return np.clip(val, 0, 255), edge * inside

def put(canvas, alpha_canvas, spr, cx, cy, gain=1.0):
    val, a = spr; h, w = val.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xs, ys = max(0, x0), max(0, y0); xe, ye = min(W, x0 + w), min(H, y0 + h)
    if xe <= xs or ye <= ys: return
    v = val[ys - y0:ye - y0, xs - x0:xe - x0] * gain; al = a[ys - y0:ye - y0, xs - x0:xe - x0]
    canvas[ys:ye, xs:xe] = canvas[ys:ye, xs:xe] * (1 - al) + v * al

def blob(rx, ry, ang=0.0, light=(-0.4, -0.6), base=240, lo=55):
    """shaded ellipsoid sprite, rotated by ang (radians)."""
    R = int(max(rx, ry)) + 2; n = 2 * R
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = xx - R + .5, yy - R + .5
    ca, sa = math.cos(ang), math.sin(ang)
    u = (X * ca + Y * sa) / rx; v = (-X * sa + Y * ca) / ry
    d2 = u * u + v * v; z = np.sqrt(np.clip(1 - d2, 0, 1))
    nx = (u * ca - v * sa); ny = (u * sa + v * ca)
    lx, ly = light; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
    shade = np.clip(nx * lx + ny * ly + z * lz, 0, 1)
    val = lo + (base - lo) * shade ** 0.9
    a = np.clip((1 - np.sqrt(d2)) * min(rx, ry) * 0.9, 0, 1)
    return np.clip(val, 0, 255), a

HEAD = blob(44, 44); TORSO_SIT = blob(64, 70); TORSO = blob(60, 80)
FOOT = blob(30, 16); ARM_DOWN = blob(15, 34, 0.35); HAND = blob(13, 13)
ARMS = {k: blob(15, 36, math.radians(a)) for k, a in ((0, 25), (1, 0), (2, -20), (3, -35), (4, -45))}

def shadow(c, cx, floor, w, k=1.0):
    yy, xx = np.ogrid[0:H, 0:W]
    c *= 1 - 0.55 * k * np.exp(-(((xx - cx) / w) ** 2 + ((yy - floor) / 14) ** 2))

def figure(c, t, cx, floor, hunch, reach, light):
    """hunch 1 = sitting head-down, 0 = standing; reach 0..1 raises the right arm."""
    g = 0.5 + 0.62 * light
    shadow(c, cx, floor + 4, 95)
    put(c, None, FOOT, cx - 30, floor - 10, g); put(c, None, FOOT, cx + 30 + 10 * hunch, floor - 10, g)
    ty = floor - 78 + 16 * hunch
    put(c, None, TORSO_SIT if hunch > .5 else TORSO, cx, ty, g)
    # left arm resting
    put(c, None, ARM_DOWN, cx - 58, ty + 6, g * 0.9)
    # right arm: holding phone (bent forward) -> down -> raised to the light
    if reach <= 0:
        put(c, None, ARMS[0], cx + 54 - 6 * hunch, ty + 4 - 10 * hunch, g * 0.95)
        hand = (cx + 40, ty - 22 * hunch + 20 * (1 - hunch))
    else:
        phi = math.radians(165 - 135 * reach)            # angle from straight up: down -> up-right
        sx, sy = cx + 40, ty - 48
        dx, dy = math.sin(phi), -math.cos(phi)
        put(c, None, blob(15, 40, phi), sx + dx * 36, sy + dy * 36, g)
        hand = (sx + dx * 68, sy + dy * 68)
        put(c, None, HAND, hand[0], hand[1], g)
    hx = cx + 30 * hunch; hy = ty - 118 + 52 * hunch
    put(c, None, HEAD, hx, hy, g)
    return hx, hy, ty, hand

def glow_layer(cx, cy, r, strength):
    yy, xx = np.ogrid[0:H, 0:W]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    return strength * 255 * np.exp(-(d / r) ** 2)

def sun(c, t, cx, cy, k, rot):
    if k <= 0: return
    c += glow_layer(cx, cy, 260, 0.35 * k)
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    R = 70 * (0.8 + 0.2 * k)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=int(255 * k))
    for i in range(24):                                            # rays
        a = rot + i * math.pi / 12; r1, r2 = R + 22, R + (48 if i % 2 else 36)
        d.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)),
               fill=int(170 * k), width=4)
    for rr, wv in ((R + 70, 2), (R + 120, 1)):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=int(110 * k), width=wv)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    c[:] = np.maximum(c, a)

def beam(c, sx, sy, tx, ty, k):
    if k <= 0: return
    im = Image.new('L', (W // 4, H // 4), 0); d = ImageDraw.Draw(im)
    s = 4; spread = 70
    d.polygon([(sx / s - 6, sy / s), (sx / s + 6, sy / s), (tx / s + spread / s, ty / s), (tx / s - spread / s, ty / s)],
              fill=int(120 * k))
    im = im.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    c += np.asarray(im, np.float32)

def phone(c, x, y, k):
    if k <= 0: return
    c += glow_layer(x, y, 70, 0.55 * k)
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).rounded_rectangle((x - 13, y - 22, x + 13, y + 22), 5, fill=int(250 * k))
    c[:] = np.maximum(c, np.asarray(im, np.float32))

def hearts(c, t, x, y, k):
    if k <= 0: return
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for i, (dx, sp, sz) in enumerate(((-60, .9, 30), (40, 1.1, 24), (-10, .7, 36), (70, 1.3, 22))):
        p = ((t * sp * 0.35 + i * .27) % 1)
        hx, hy = x + dx + 10 * math.sin(t * 2 + i), y - 40 - p * 260
        a = int(220 * k * math.sin(p * math.pi))
        r = sz / 2
        d.ellipse((hx - r, hy - r, hx, hy), fill=a); d.ellipse((hx, hy - r, hx + r, hy), fill=a)
        d.polygon([(hx - r, hy - r / 2), (hx + r, hy - r / 2), (hx, hy + r)], fill=a)
    c[:] = np.maximum(c, np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32))

def text(c, s, size, y, k, x=None):
    if k <= 0: return
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = FB(size)
    tw = d.textlength(s, font=f); xx = (W - tw) / 2 if x is None else x
    d.text((xx, y), s, font=f, fill=int(255 * k))
    c[:] = np.maximum(c, np.asarray(im, np.float32))

rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 7, (H, W)).astype(np.float32) for _ in range(6)]

def frame(t):
    c = BG.copy()
    floor = int(H * 0.70) + 60; cx = W / 2 - 40
    sunk = seg(t, 6.5, 9.0); light = sunk
    sx, sy = W * 0.70, H * 0.17 + 40 * (1 - sunk)
    sun(c, t, sx, sy, sunk, t * 0.15)
    hunch = 1 - seg(t, 8.8, 10.4); reach = seg(t, 10.6, 11.8)
    beam(c, sx, sy, cx + 10, floor - 90, seg(t, 7.6, 9.4))
    hx, hy, ty, hand = figure(c, t, cx, floor, hunch, reach, light)
    ph = (1 - seg(t, 8.4, 9.2)) * (0.85 + 0.15 * math.sin(t * 7) if 4.6 < t < 6.8 else 1)
    phone(c, hx + 14, hy + 62, ph * seg(t, 0.2, 1.2))
    hearts(c, t, cx, hy, seg(t, 11.5, 12.5))
    # words
    text(c, "3am.", 86, 300, seg(t, .6, 1.2) * (1 - seg(t, 3.6, 4.0)))
    text(c, "still scrolling.", 64, 400, seg(t, 1.8, 2.4) * (1 - seg(t, 3.6, 4.0)))
    text(c, "still empty.", 86, 330, seg(t, 4.3, 4.9) * (1 - seg(t, 6.2, 6.6)))
    text(c, "GOD", 150, 330, seg(t, 12.0, 12.4), x=50)
    text(c, "was there the whole time.", 44, 505, seg(t, 12.8, 13.4), x=56)
    c += GRAIN[int(t * FPS) % 6]
    return np.clip(c, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = sys.argv[1]
    if len(sys.argv) > 2:                       # check stills
        d = sys.argv[2]; os.makedirs(d, exist_ok=True)
        for t in (1.5, 5.0, 8.0, 10.0, 12.2, 14.0):
            Image.fromarray(frame(t)).save(f'{d}/t{t:04.1f}.jpg', quality=88)
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                          '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print(out)
