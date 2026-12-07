"""Shared toolkit for the three 'luxury CGI' product films (7 Dec 2026), rebuilt by hand with real Mi Amor Paris
product cutouts: backgrounds (atelier, stage, lattice, rain stage), sprites with reflections, glitter / gold dust /
rain / sparkles, golden liquid, drips, pedestals, grading, end card, synth music helpers."""
import math, os, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H, FPS, SR = 1080, 1920, 25, 48000
R = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + "/../..") + "/"
CUT = R + "assets/cutouts/"
GOLD = (214, 178, 110); GOLD2 = (240, 214, 160); IVORY = (250, 246, 236)

def cl(x): return max(0., min(1., x))
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def lerp(a, b, u): return a + (b - a) * u

def MS(s, st="Medium"):
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", s); f.set_variation_by_name(st); return f
def COR(s, st="Medium"):
    f = ImageFont.truetype(R + "assets/fonts/CormorantGaramond[wght].ttf", s); f.set_variation_by_name(st); return f
def BOD(s, st="Regular"):
    f = ImageFont.truetype(R + "assets/fonts/BodoniModa[opsz,wght].ttf", s); f.set_variation_by_name(st); return f

# ---------------- sprites ----------------
_SP, _SZ = {}, {}
SPRITES = {"lita": "liita.png", "flora": "flora5_perf.png", "moksha": "moksha.png", "rossa": "derossa.png", "missaqua": "missaqua_perf.png",
           "mraqua": "mraqua_perf.png", "candle": "aquaoudh_candle.png", "anahata": "anahata_lit.png", "logo": "logo_gold.png",
           "orange": "ingredients/ing_orangehalf.png", "lemon": "ingredients/ing_lemon.png", "sprig": "ingredients/ing_sprig.png", "jasmine": "ingredients/jasmine.png"}
def sprite(name):
    if name not in _SP:
        im = Image.open(CUT + SPRITES[name]).convert("RGBA"); _SP[name] = im.crop(im.getbbox())
    return _SP[name]
def sized(name, h, sharpen=True):
    k = (name, int(h))
    if k not in _SZ:
        s = sprite(name); im = s.resize((max(1, int(s.width * h / s.height)), int(h)), Image.LANCZOS)
        if sharpen and h > s.height * 1.2: im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))
        if len(_SZ) > 300: _SZ.clear()
        _SZ[k] = im
    return _SZ[k]

def tint(im, rgb=(1, 1, 1), bright=1.0, con=1.0):
    a = np.asarray(im).astype(np.float32); c = a[..., :3]
    c = ((c - 128) * con + 128) * bright * np.array(rgb, np.float32); a[..., :3] = np.clip(c, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")

def place(cv, name, cx, by, h, rot=0., reflect=None, shadow=True, alpha=1., blur=0., light=None, rim=None):
    """bottle-style sprite: bottom centre at (cx, by); reflect = opacity of the mirror image on a glossy floor"""
    s = sized(name, h)
    if light: s = tint(s, *light)
    if rim:  # warm rim light on both edges
        a = np.asarray(s).astype(np.float32); w_ = a.shape[1]; x = np.linspace(-1, 1, w_)[None, :, None]
        a[..., :3] = np.clip(a[..., :3] + np.array(rim, np.float32) * np.clip(np.abs(x) * 1.6 - .9, 0, 1) ** 2 * 120, 0, 255); s = Image.fromarray(a.astype(np.uint8), "RGBA")
    if blur: s = s.filter(ImageFilter.GaussianBlur(blur))
    if rot: s = s.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    x0, y0 = int(cx - s.width / 2), int(by - s.height)
    if shadow:
        sh = Image.new("RGBA", (W, H)); sw = s.width * .62
        ImageDraw.Draw(sh).ellipse((cx - sw, by - h * .03, cx + sw, by + h * .03), fill=(0, 0, 0, int(150 * alpha)))
        cv.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, h / 30))))
    if reflect:
        r = s.transpose(Image.FLIP_TOP_BOTTOM)
        ramp = np.clip(1 - np.linspace(0, 1, r.height) / .55, 0, 1) ** 1.6 * reflect
        ra = (np.asarray(r.getchannel("A")).astype(np.float32) * ramp[:, None]).astype(np.uint8); r.putalpha(Image.fromarray(ra))
        paste_rgba(cv, r.filter(ImageFilter.GaussianBlur(2)), x0, by)
    paste_rgba(cv, s, x0, y0)

def paste_rgba(cv, s, x, y):
    """alpha_composite that tolerates negative / off-canvas positions"""
    x, y = int(x), int(y); sx0, sy0 = max(0, -x), max(0, -y); x1, y1 = min(W, x + s.width), min(H, y + s.height)
    if x1 <= max(0, x) or y1 <= max(0, y): return
    cv.alpha_composite(s.crop((sx0, sy0, sx0 + x1 - max(0, x), sy0 + y1 - max(0, y))), (max(0, x), max(0, y)))

def place_free(cv, name, cx, cy, h, rot=0., alpha=1., blur=0., light=None):
    """centre-anchored sprite (ingredients, floating bottles)"""
    s = sized(name, h)
    if light: s = tint(s, *light)
    if blur > .3: s = s.filter(ImageFilter.GaussianBlur(blur))
    if rot: s = s.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    paste_rgba(cv, s, cx - s.width / 2, cy - s.height / 2)

# ---------------- backgrounds ----------------
_BG = {}
def radial(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); return np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)

def bg_atelier(t, tone=(70, 42, 22), dark=(8, 5, 3)):
    key = ("atelier", tone, dark)
    if key not in _BG:
        r = radial(540, 900, 900, 1300); a = np.clip(1 - r, 0, 1) ** 1.4
        img = np.array(dark, np.float32) + (np.array(tone, np.float32) - np.array(dark, np.float32)) * a[..., None]
        rng = np.random.default_rng(1); bok = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(bok)
        for _ in range(38):
            x, y, rr = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(25, 90); c = tuple(int(v) for v in np.array(tone) * 2.6)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (int(rng.uniform(15, 45)),))
        _BG[key] = (Image.fromarray(img.astype(np.uint8)).convert("RGBA"), bok.filter(ImageFilter.GaussianBlur(14)))
    base, bok = _BG[key]; out = base.copy(); paste_rgba(out, bok, int(18 * math.sin(t * .4)), int(-30 * t % 60) - 30); return out

def bg_stage(t, wall=(176, 132, 84), floor=(196, 156, 98)):
    key = ("stage", wall, floor)
    if key not in _BG:
        yy = np.linspace(0, 1, H)[:, None, None]; img = np.zeros((H, W, 3), np.float32)
        r = radial(540, 700, 700, 900); spot = np.clip(1.15 - r, .25, 1)[..., None]
        img[:] = np.array(wall, np.float32) * spot * .9
        fy = 1350; img[fy:] = np.array(floor, np.float32) * (0.55 + .45 * np.clip(radial(540, 1500, 800, 500)[fy:], 0, 1)[..., None] * -1 + .45)
        rng = np.random.default_rng(2); n = rng.normal(0, 1, (H - fy, W)); n = np.clip(n, -2, 3)
        img[fy:] += (n * 9)[..., None] * np.array([1, .85, .6])
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
        for i, (x0, x1) in enumerate([(90, 990), (150, 930)]):  # wall panel moulding
            d.rounded_rectangle((x0, 260 + 60 * i, x1, fy - 120 + 40 * i), 40, outline=(225, 190, 140, 120), width=4)
        d.line((0, fy, W, fy), fill=(120, 86, 50, 200), width=3)
        _BG[key] = im.filter(ImageFilter.GaussianBlur(3))
    return _BG[key].copy()

def lattice_layer(scale=1.0, col=GOLD, width=5, glow=True):
    """Dior-like woven cannage lattice: two diagonal line families + octagon knots"""
    S = int(240 * scale); im = Image.new("RGBA", (W * 2, H * 2)); d = ImageDraw.Draw(im)
    for k in range(-30, 40):
        x = k * S; d.line((x, 0, x + H * 2, H * 2), fill=col + (230,), width=width); d.line((x + H * 2, 0, x, H * 2), fill=col + (230,), width=width)
    for i in range(-2, W * 2 // S + 3):
        for j in range(-2, H * 2 // S + 3):
            cx, cy = i * S, j * S; r = S * .16; d.regular_polygon((cx, cy, r), 8, outline=col + (255,), width=width)
    if glow:
        g = im.filter(ImageFilter.GaussianBlur(10)); im = Image.alpha_composite(g, im)
    return im

def bg_lattice(t, tone=(40, 22, 10), col=GOLD, zoom=1.0, drift=(0, 0)):
    key = ("lat", tone, col)
    if key not in _BG:
        r = radial(540, 960, 800, 1200); a = np.clip(1 - r, 0, 1) ** 1.2
        base = Image.fromarray((np.array((6, 3, 2), np.float32) + (np.array(tone, np.float32)) * a[..., None]).astype(np.uint8)).convert("RGBA")
        back = lattice_layer(.75, tuple(int(c * .45) for c in col), 3, False).filter(ImageFilter.GaussianBlur(4))
        front = lattice_layer(1.15, col, 4)
        _BG[key] = (base, back, front)
    base, back, front = _BG[key]; out = base.copy()
    for lay, par, al in [(back, .5, .6), (front, 1.0, .8)]:
        z = zoom * (1 + .04 * par * t); cw, ch = W / z, H / z
        ox = W - cw / 2 + drift[0] * par * t; oy = H - ch / 2 + drift[1] * par * t
        crop = lay.crop((int(ox - cw / 2), int(oy - ch / 2), int(ox + cw / 2), int(oy + ch / 2))).resize((W, H), Image.BILINEAR)
        if al < 1: crop.putalpha(crop.getchannel("A").point(lambda v: int(v * al)))
        out.alpha_composite(crop)
    # dim the lattice toward the edges, warm light in the middle
    v = Image.fromarray((np.clip(radial(540, 960, 760, 1100) - .55, 0, 1) * 300).clip(0, 255).astype(np.uint8))
    out.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (v,)))
    return out

def bg_rain(t, spot_x=540):
    key = ("rain",)
    if key not in _BG:
        img = np.zeros((H, W, 3), np.float32) + 6
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cone = np.clip(1 - np.abs(xx - spot_x) / (120 + yy * .22), 0, 1) ** 1.5 * np.clip(1.25 - yy / H, 0, 1)
        img += cone[..., None] * np.array([70, 78, 92]) * .9
        fy = 1380; fl = np.clip(1 - radial(540, 1420, 620, 220)[fy:], 0, 1) ** 1.3
        img[fy:] += fl[..., None] * np.array([40, 46, 58])
        _BG[key] = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")
    return _BG[key].copy()

# ---------------- particles ----------------
class Particles:
    def __init__(self, n, seed, xr=(0, W), yr=(-200, H), size=(1.5, 6), vy=(80, 220), vx=(-20, 20), col=GOLD2, twinkle=True):
        g = np.random.default_rng(seed); self.n = n
        self.x = g.uniform(*xr, n); self.y = g.uniform(*yr, n); self.s = g.uniform(*size, n) ** 1.0
        self.vy = g.uniform(*vy, n); self.vx = g.uniform(*vx, n); self.ph = g.uniform(0, 6.28, n); self.f = g.uniform(3, 9, n)
        self.col = col; self.tw = twinkle; self.yr = yr
    def draw(self, cv, t, alpha=1., blur_big=True, spread=None):
        lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); glow = Image.new("RGBA", (W, H)); dg = ImageDraw.Draw(glow)
        span = self.yr[1] - self.yr[0] + 400
        for i in range(self.n):
            y = (self.y[i] + self.vy[i] * t - self.yr[0]) % span + self.yr[0] - 200; x = self.x[i] + self.vx[i] * t + 14 * math.sin(t * 1.3 + self.ph[i])
            a = alpha * (0.55 + .45 * math.sin(t * self.f[i] + self.ph[i])) if self.tw else alpha
            s = self.s[i]; c = self.col + (int(255 * cl(a)),)
            d.ellipse((x - s, y - s, x + s, y + s), fill=c)
            if s > 3.5: dg.ellipse((x - s * 3, y - s * 3, x + s * 3, y + s * 3), fill=self.col + (int(70 * cl(a)),))
        cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6))); cv.alpha_composite(lay)

def stars(cv, t, seed, n=10, area=(0, 0, W, H), size=(12, 34), col=(255, 240, 210), rate=1.6):
    """4-point twinkle stars that pop and fade"""
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(n):
        x, y = g.uniform(area[0], area[2]), g.uniform(area[1], area[3]); s = g.uniform(*size); ph = g.uniform(0, 1)
        u = (t * rate + ph) % 1.0; a = math.sin(u * math.pi) ** 3
        if a < .02: continue
        L = s * a; c = col + (int(255 * a),)
        d.line((x - L, y, x + L, y), fill=c, width=2); d.line((x, y - L, x, y + L), fill=c, width=2)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=c)
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(.6))); g2 = lay.filter(ImageFilter.GaussianBlur(5)); cv.alpha_composite(g2)

def rain(cv, t, seed, n=220, alpha=1., speed=2400, length=(30, 90)):
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    xs = g.uniform(0, W, n); ys = g.uniform(0, H, n); ln = g.uniform(*length, n); sp = g.uniform(.7, 1.2, n); wd = g.integers(1, 3, n)
    for i in range(n):
        y = (ys[i] + speed * sp[i] * t) % (H + 200) - 100; x = xs[i] + .05 * (y)
        d.line((x, y, x + .05 * ln[i], y + ln[i]), fill=(200, 215, 235, int(120 * alpha)), width=int(wd[i]))
    cv.alpha_composite(lay)

def splashes(cv, t, seed, y=1400, n=26, x_range=(80, 1000), rate=3.0, alpha=1.):
    """little crown splashes on the wet floor"""
    g = np.random.default_rng(seed); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for i in range(n):
        x = g.uniform(*x_range); yy = y + g.uniform(-30, 160); ph = g.uniform(0, 1); s = g.uniform(.6, 1.4)
        u = (t * rate * g.uniform(.6, 1.2) + ph) % 1.0
        if u > .45: continue
        v = u / .45; r = 26 * s * v; a = int(200 * (1 - v) * alpha)
        d.ellipse((x - r, yy - r * .22, x + r, yy + r * .22), outline=(210, 225, 245, a), width=2)
        for k in range(5):
            ang = math.pi * (.15 + .7 * k / 4); dx = math.cos(ang) * r * 1.1; dy = -math.sin(ang) * 40 * s * math.sin(v * math.pi)
            d.ellipse((x + dx - 2.5, yy + dy - 2.5, x + dx + 2.5, yy + dy + 2.5), fill=(220, 232, 250, a))
    cv.alpha_composite(lay)

# ---------------- liquid + drips ----------------
def gold_waves(t, base=(176, 108, 30), hi=(255, 236, 190), dark=(36, 16, 4), freq=1.0):
    """macro of slow golden liquid folds: layered sines -> height field -> lambert + specular from a top-left light"""
    yy, xx = np.mgrid[0:H:2, 0:W:2].astype(np.float32); yy /= 960 / freq; xx /= 540 / freq
    hgt = (np.sin(yy * 4.0 + xx * 1.1 + t * 1.4) * .9 + np.sin(yy * 7.5 - xx * 1.9 - t * 1.9 + 1.3) * .45
           + np.sin(xx * 3.2 + yy * 1.6 + t * .8) * .35 + np.sin(yy * 13 + xx * .7 + t * 2.6) * .12)
    gy, gx = np.gradient(hgt * 40)
    nx, ny, nz = -gx, -gy, np.ones_like(gx); nl = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / nl, ny / nl, nz / nl
    lx, ly, lz = -.45, -.6, .66; lam = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    hx, hy, hz = lx, ly, lz + 1; hl = math.sqrt(hx * hx + hy * hy + hz * hz); spec = np.clip((nx * hx + ny * hy + nz * hz) / hl, 0, 1) ** 60
    c = np.array(dark, np.float32) + (np.array(base, np.float32) - np.array(dark, np.float32)) * (lam ** 1.6)[..., None]
    c = c + (np.array(hi, np.float32) - c) * np.clip(spec * 1.4, 0, 1)[..., None]
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    return im.filter(ImageFilter.GaussianBlur(.8))

def drip(cv, x, y0, u, length=520, w=16, col=(200, 128, 30)):
    """a glossy amber drop running down glass; u 0..1 progress"""
    if u <= 0: return
    L = length * eo(u); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    for k in range(int(L)):
        ww = w * (.35 + .65 * (k / max(1, L)) ** .5); d.ellipse((x - ww / 2, y0 + k - 2, x + ww / 2, y0 + k + 2), fill=col + (235,))
    bw = w * 1.25; d.ellipse((x - bw / 2, y0 + L - bw * .5, x + bw / 2, y0 + L + bw * .9), fill=col + (245,))
    d.line((x - w * .18, y0, x - w * .18, y0 + L), fill=(255, 225, 170, 180), width=3)
    d.ellipse((x - bw * .25, y0 + L - bw * .1, x - bw * .05, y0 + L + bw * .2), fill=(255, 240, 210, 230))
    cv.alpha_composite(lay.filter(ImageFilter.GaussianBlur(.8)))

# ---------------- pedestals ----------------
def pedestal(cv, cx, top_y, w, h, col=(170, 120, 70), rope=True, alpha=1.):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); e = w * .16
    x0, x1 = cx - w / 2, cx + w / 2
    # body with horizontal shading via columns
    for i in range(int(w)):
        u = i / w; sh = .45 + .75 * math.sin(u * math.pi) ** .7; c = tuple(int(min(255, v * sh)) for v in col)
        d.line((x0 + i, top_y, x0 + i, top_y + h), fill=c + (255,))
    if rope:
        for k in range(int(h / 9)):
            y = top_y + 6 + k * 9; d.arc((x0, y - e, x1, y + e), 0, 180, fill=tuple(int(v * .7) for v in col) + (150,), width=2)
    d.ellipse((x0, top_y + h - e, x1, top_y + h + e), fill=tuple(int(v * .55) for v in col) + (255,))
    d.ellipse((x0, top_y - e, x1, top_y + e), fill=tuple(min(255, int(v * 1.25)) for v in col) + (255,))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    cv.alpha_composite(lay)

# ---------------- camera / grade ----------------
def zoomcrop(im, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return im
    cw, ch = W / z, H / z; x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

_VIG = {}
def grade(im, warm=(1.04, 1.0, .9), vig=.55, grain=4., t=0., lift=6):
    a = np.asarray(im.convert("RGB")).astype(np.float32); a = a * np.array(warm, np.float32) + lift
    if vig not in _VIG: _VIG[vig] = np.clip(1 - vig * np.clip(radial(540, 960, 760, 1150) - .45, 0, 1) ** 1.3, 0, 1)[..., None].astype(np.float32)
    a *= _VIG[vig]
    if grain: a += np.random.default_rng(int(t * 1000) % 9973).normal(0, grain, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def dof_blur(im, band_y, band_h, amount=8):
    """tilt-shift style: sharp band, blur above/below"""
    b = im.filter(ImageFilter.GaussianBlur(amount)); yy = np.abs(np.arange(H) - band_y) / band_h
    m = (np.clip(yy - 1, 0, 1) * 255).astype(np.uint8); M = Image.fromarray(np.repeat(m[:, None], W, 1))
    return Image.composite(b, im, M)

def flash(cv, u, d=.12, col=(255, 236, 200), a=150):
    if 0 <= u < d: cv.alpha_composite(Image.new("RGBA", (W, H), col + (int(a * (1 - u / d)),)))

def fade_black(cv, a):
    if a > 0: cv.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * cl(a)))))

def ctext(cv, y, s, f, fill, a=1., spacing=0, anchor="mm"):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    if spacing:
        tw = sum(d.textlength(c, font=f) for c in s) + spacing * (len(s) - 1); x = W / 2 - tw / 2
        for c in s: d.text((x, y), c, font=f, fill=fill + (int(255 * a),), anchor="lm"); x += d.textlength(c, font=f) + spacing
    else: d.text((W / 2, y), s, font=f, fill=fill + (int(255 * a),), anchor=anchor)
    cv.alpha_composite(lay)

def endcard(t, u, title="MI AMOR PARIS", sub="THE COLLECTION", line2="miamorparis.in", tone=(0, 0, 0)):
    cv = Image.new("RGBA", (W, H), tone + (255,))
    lw = 230; l = sized("logo", int(sprite("logo").height * lw / sprite("logo").width)); a = ss(u / .5)
    l2 = l.copy(); l2.putalpha(l.getchannel("A").point(lambda v: int(v * a))); cv.alpha_composite(l2, ((W - l.width) // 2, 740))
    ctext(cv, 1060, title, COR(92, "SemiBold"), IVORY, ss((u - .25) / .5), spacing=12)
    ctext(cv, 1150, sub, MS(32, "Medium"), GOLD, ss((u - .55) / .5), spacing=10)
    ctext(cv, 1700, line2, MS(30, "Regular"), IVORY, ss((u - .9) / .5) * .8)
    return cv

# ---------------- music ----------------
def note(m): return 440 * 2 ** ((m - 69) / 12)
def write_wav(path, x):
    x = x / (np.abs(x).max() + 1e-9) * .85
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
def lp1(x, a):
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x, axis=0)
