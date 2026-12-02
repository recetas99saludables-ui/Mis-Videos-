import numpy as np, cv2, subprocess, sys, math, os
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
DUR = 32.8  # v2: final más corto (antes 34.0 con ~2.5 s estáticos)
VAR = os.environ.get('VARIANT', '916')
TOP = 300 if VAR == '916' else 450
RY0, RSP, RS = (300, 172, 1.0) if VAR == '916' else (432, 150, 0.86)
UP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fuentes') + '/'
V1 = UP + 'a3c7c59b-video_1.mp4'; V2 = UP + 'a5a1a44f-video_2.mp4'; V3 = UP + '44826b10-video_3.mp4'
IMG1 = UP + 'dab06943-image.jpg'; IMG2 = UP + '044a10fa-image.jpg'; IMG4 = UP + 'bac2caed-image.jpg'
FD = '/usr/share/fonts/opentype/inter/'
FB = FD + 'InterDisplay-Bold.otf'; FSB = FD + 'InterDisplay-SemiBold.otf'; FXB = FD + 'InterDisplay-ExtraBold.otf'
FM = FD + 'Inter-Medium.otf'; FR = FD + 'Inter-Regular.otf'; FTB = FD + 'Inter-SemiBold.otf'

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo_cubic(x): return 1 - (1 - x) ** 3
def eo_quint(x): return 1 - (1 - x) ** 5
def eo_expo(x): return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eio_sine(x): return -(math.cos(math.pi * x) - 1) / 2
def p(t, a, d, e=eo_cubic): return e(clamp((t - a) / d))
def lerp(a, b, x): return a + (b - a) * x
def spring(t, a, period=0.62, damp=0.74):
    x = t - a
    if x <= 0: return 0.0
    w = 2 * math.pi / period; z = damp; wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * x) * (math.cos(wd * x) + z / math.sqrt(1 - z * z) * math.sin(wd * x))
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

# ---------------------------------------------------------------- elements (premultiplied float RGBA)
def to_el(img):
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    return np.ascontiguousarray(a)

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

_tc = {}
def text_el(txt, path, size, color='#FFFFFF', track=0, grad=None, shadow=0):
    k = (txt, path, size, color, track, grad, shadow)
    if k in _tc: return _tc[k]
    f = font(path, size); asc, desc = f.getmetrics()
    pad = 6 + shadow * 3
    wid = int(f.getlength(txt) + track * max(len(txt) - 1, 0)) + 2 * pad
    hgt = asc + desc + 2 * pad
    m = Image.new('L', (wid, hgt), 0); d = ImageDraw.Draw(m)
    if track == 0: d.text((pad, pad), txt, font=f, fill=255)
    else:
        for i, ch in enumerate(txt):
            d.text((pad + f.getlength(txt[:i]) + i * track, pad), ch, font=f, fill=255)
    A = np.asarray(m).astype(np.float32) / 255
    if shadow: A = cv2.GaussianBlur(A, (0, 0), shadow)
    if grad:
        c1, c2 = np.array(hexc(grad[0]), np.float32), np.array(hexc(grad[1]), np.float32)
        xs = np.linspace(0, 1, wid, dtype=np.float32)[None, :, None]
        col = np.broadcast_to(c1 * (1 - xs) + c2 * xs, (hgt, wid, 3))
    else:
        col = np.broadcast_to(np.array(hexc(color), np.float32), (hgt, wid, 3))
    el = np.ascontiguousarray(np.dstack([col * A[..., None], A]).astype(np.float32))
    _tc[k] = el
    return el

def text_w(txt, path, size, track=0):
    return font(path, size).getlength(txt) + track * max(len(txt) - 1, 0)

def place(F, el, cx, cy, s=1.0, op=1.0, blur=0.0, rot=0.0):
    if op <= 0.003 or s <= 0.01: return
    h, w = el.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, s)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    pts = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float32) @ M.T
    pad = int(blur * 3) + 2
    x0 = int(max(0, math.floor(pts[:, 0].min()) - pad)); x1 = int(min(W, math.ceil(pts[:, 0].max()) + pad))
    y0 = int(max(0, math.floor(pts[:, 1].min()) - pad)); y1 = int(min(H, math.ceil(pts[:, 1].max()) + pad))
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    patch = cv2.warpAffine(el, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if blur > 0.4: patch = cv2.GaussianBlur(patch, (0, 0), blur)
    if op < 1: patch *= op
    a = patch[..., 3:4]
    reg = F[y0:y1, x0:x1]
    reg *= (1 - a); reg += patch[..., :3]

def place_persp(F, el, cx, cy, s=1.0, ry=0.0, rx=0.0, op=1.0, blur=0.0, f=2200.0):
    h, w = el.shape[:2]
    pts3 = np.array([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]], np.float32) * s
    a, b = math.radians(ry), math.radians(rx)
    Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]], np.float32)
    Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]], np.float32)
    P = pts3 @ (Rx @ Ry).T
    dst = np.stack([P[:, 0] * f / (f + P[:, 2]) + cx, P[:, 1] * f / (f + P[:, 2]) + cy], 1).astype(np.float32)
    pad = int(blur * 3) + 2
    x0 = int(max(0, dst[:, 0].min() - pad)); x1 = int(min(W, dst[:, 0].max() + pad))
    y0 = int(max(0, dst[:, 1].min() - pad)); y1 = int(min(H, dst[:, 1].max() + pad))
    if x1 <= x0 or y1 <= y0: return
    src = np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32)
    Mp = cv2.getPerspectiveTransform(src, dst - np.array([x0, y0], np.float32))
    patch = cv2.warpPerspective(el, Mp, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                                borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    if blur > 0.4: patch = cv2.GaussianBlur(patch, (0, 0), blur)
    if op < 1: patch *= op
    a = patch[..., 3:4]; reg = F[y0:y1, x0:x1]; reg *= (1 - a); reg += patch[..., :3]

_rc = {}
def rrect_mask(w, h, r):
    k = (w, h, int(r))
    if k in _rc: return _rc[k]
    S = 3
    m = Image.new('L', (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=max(0, int(r * S)), fill=255)
    a = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    if len(_rc) > 400: _rc.clear()
    _rc[k] = a
    return a

_sc = {}
def shadow_el(w, h, r, blur=34):
    k = (w // 4, h // 4, int(r), blur)
    if k in _sc: return _sc[k]
    pad = blur * 3
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = rrect_mask(w, h, r)
    m = cv2.GaussianBlur(m, (0, 0), blur)
    el = np.dstack([np.zeros_like(m)] * 3 + [m]).astype(np.float32)
    if len(_sc) > 200: _sc.clear()
    _sc[k] = el
    return el

_bc = {}
def border_el(w, h, r, color='#FFFFFF', lw=2):
    k = (w, h, int(r), color, lw)
    if k in _bc: return _bc[k]
    S = 3
    m = Image.new('L', (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=int(r * S), outline=255, width=lw * S)
    a = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    c = np.array(hexc(color), np.float32)
    el = np.dstack([a[..., None] * c, a]).astype(np.float32)
    if len(_bc) > 300: _bc.clear()
    _bc[k] = el
    return el

def fblur(F, s):
    if s < 0.5: return F
    sm = cv2.resize(F, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(0.3, s / 4))
    return cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)

def glass(F, cx, cy, w, h, r, op=1.0, tint='#FFFFFF', ta=0.66, blur=30, border=0.45, shadow=0.20, bcol='#FFFFFF'):
    if op <= 0.003: return
    w = int(round(w)); h = int(round(h)); r = min(r, h / 2, w / 2)
    if w < 4 or h < 4: return
    x0 = int(round(cx - w / 2)); y0 = int(round(cy - h / 2))
    if shadow > 0: place(F, shadow_el(w, h, r), x0 + w / 2, y0 + h / 2 + 20, 1, op * shadow)
    pad = int(blur * 2)
    X0 = max(0, x0 - pad); Y0 = max(0, y0 - pad); X1 = min(W, x0 + w + pad); Y1 = min(H, y0 + h + pad)
    if X1 - X0 < 8 or Y1 - Y0 < 8: return
    reg = F[Y0:Y1, X0:X1]
    sw, sh = max(2, (X1 - X0) // 4), max(2, (Y1 - Y0) // 4)
    b = cv2.resize(reg, (sw, sh), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(b, (0, 0), blur / 4)
    b = cv2.resize(b, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_LINEAR)
    cx0 = max(0, x0); cy0 = max(0, y0); cx1 = min(W, x0 + w); cy1 = min(H, y0 + h)
    if cx1 <= cx0 or cy1 <= cy0: return
    bb = b[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0]
    g = bb * (1 - ta) + np.array(hexc(tint), np.float32) * ta
    m = rrect_mask(w, h, r)[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0][..., None] * op
    F[cy0:cy1, cx0:cx1] = F[cy0:cy1, cx0:cx1] * (1 - m) + g * m
    if border > 0: place(F, border_el(w, h, r, bcol), x0 + w / 2, y0 + h / 2, 1, op * border)

def scale_frame(F, s, blur=0.0, cx=W / 2, cy=H / 2):
    if abs(s - 1) > 1e-4:
        M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy]], np.float32)
        F = cv2.warpAffine(F, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return fblur(F, blur)

# ---------------------------------------------------------------- sources
_seg = {}
def seg(path, start, dur):
    k = (path, start, dur)
    if k not in _seg:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-t', str(dur),
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _seg[k] = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)
    return _seg[k]

def fit(src, zoom=1.0, px=0.0, py=0.0, interp=cv2.INTER_CUBIC):
    h, w = src.shape[:2]
    s = max(W / w, H / h) * zoom
    M = np.array([[s, 0, W / 2 - s * w / 2 + px], [0, s, H / 2 - s * h / 2 + py]], np.float32)
    out = cv2.warpAffine(src, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
    if out.dtype == np.uint8: out = out.astype(np.float32) / 255
    return out

def clipf(path, start, dur, lt, zoom=1.0, px=0, py=0):
    arr = seg(path, start, dur)
    x = clamp(lt * FPS, 0, len(arr) - 1.001); i = int(x); fr = x - i
    if fr < 0.08 or i + 1 >= len(arr): src = arr[i]
    elif fr > 0.92: src = arr[i + 1]
    else: src = cv2.addWeighted(arr[i], 1 - fr, arr[i + 1], fr, 0)
    return fit(src, zoom, px, py)

LUMA = np.array([.2126, .7152, .0722], np.float32)
def grade(F, exp=1.0, con=1.0, sat=1.0, warm=0.0, lift=0.0):
    if exp != 1: F *= exp
    if sat != 1:
        l = (F @ LUMA)[..., None]; F = l + (F - l) * sat
    if con != 1: F = (F - 0.5) * con + 0.5
    if warm:
        F[..., 0] *= 1 + warm; F[..., 2] *= 1 - warm
    if lift: F = F * (1 - lift) + lift
    np.clip(F, 0, 1, out=F)
    return F

def filmic(F, k=0.35, sat=1.06, warm=0.015):
    """v2: grade común para todo el metraje: curva S suave + leve calidez."""
    s = F * F * (3 - 2 * F)
    F = F * (1 - k) + s * k
    return grade(F, 1.0, 1.0, sat, warm)

# v2: fondo de malla animado (mesh gradient) calculado a baja resolución
_MW, _MH = W // 8, H // 8
_my, _mx = np.mgrid[0:_MH, 0:_MW].astype(np.float32)
_mx /= _MW; _my /= _MH
def mesh_bg(t, base, blobs):
    F = np.empty((_MH, _MW, 3), np.float32); F[:] = np.array(hexc(base), np.float32)
    for col, x0, y0, rx, ry, ax, ay, sp, ph, a in blobs:
        cx = x0 + ax * math.sin(t * sp + ph); cy = y0 + ay * math.cos(t * sp * 0.8 + ph)
        g = np.exp(-(((_mx - cx) / rx) ** 2 + ((_my - cy) / ry) ** 2))[..., None] * a
        F = F * (1 - g) + np.array(hexc(col), np.float32) * g
    F = cv2.GaussianBlur(F, (0, 0), 3)
    return cv2.resize(F, (W, H), interpolation=cv2.INTER_CUBIC)

CTA_BLOBS = [('#CDEBD2', 0.15, 0.20, 0.55, 0.30, 0.10, 0.06, 0.45, 0.0, 0.95),
             ('#FFD9BC', 0.90, 0.35, 0.50, 0.28, 0.08, 0.08, 0.38, 1.7, 0.85),
             ('#E4F3E1', 0.55, 0.70, 0.60, 0.30, 0.12, 0.05, 0.33, 3.1, 0.90),
             ('#FFE7D4', 0.10, 0.92, 0.45, 0.25, 0.06, 0.05, 0.50, 4.2, 0.80),
             ('#BFE3C6', 0.95, 0.95, 0.40, 0.25, 0.05, 0.06, 0.41, 2.4, 0.70)]
HOPE_BLOBS = [('#0F5A2C', 0.30, 0.45, 0.45, 0.22, 0.10, 0.06, 0.6, 0.0, 0.9),
              ('#0A3F3A', 0.75, 0.55, 0.45, 0.25, 0.08, 0.07, 0.5, 2.0, 0.8),
              ('#1E7A3C', 0.50, 0.50, 0.30, 0.16, 0.12, 0.05, 0.7, 4.0, 0.6)]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)[..., None]
VIG = np.clip(VIG, 0, 1).astype(np.float32)
def vignette(F, k):
    F *= (1 - k * VIG); return F

def load_img(path, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    return np.asarray(im).astype(np.float32) / 255

_static = {}
def static(name):
    if name in _static: return _static[name]
    if name == 'img1': v = load_img(IMG1, (0, 0, 1080, 1650))
    elif name == 'img2': v = load_img(IMG2)
    elif name == 'img2_bg':
        v = fit(load_img(IMG2), 1.15); v = fblur(v, 60); v = grade(v, 1.0, 0.95, 1.1, 0.02, 0.05)
    elif name == 'img2_card':
        im = load_img(IMG2); h, w = im.shape[:2]; cw = 900; ch = int(h * cw / w)
        im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA); im = grade(im, 1.03, 1.05, 1.08, 0.015)
        m = rrect_mask(cw, ch, 52)[..., None]
        v = np.dstack([im * m, m]).astype(np.float32)
    elif name == 'img4_bg':
        v = fit(load_img(IMG4), 1.0, 0, 0); v = fblur(v, 70); v = grade(v, 1.08, 0.9, 1.05, 0.02, 0.32)
    elif name == 'dark':
        g = np.clip(1 - ((yy - H * 0.35) / H) ** 2 * 1.2, 0, 1)[..., None]
        v = (np.array(hexc('#050506'), np.float32) * (1 - g) + np.array(hexc('#17171A'), np.float32) * g).astype(np.float32)
    elif name == 'redglow':
        d = ((xx - W / 2) / 620) ** 2 + ((yy - 1330) / 520) ** 2
        v = np.exp(-d * 1.6)[..., None].astype(np.float32)
    elif name == 'light':
        d = ((xx - W / 2) / 900) ** 2 + ((yy - 820) / 1100) ** 2
        g = np.clip(1 - d, 0, 1)[..., None]
        v = (np.array(hexc('#EDEDF0'), np.float32) * (1 - g) + np.array(hexc('#FBFBFD'), np.float32) * g).astype(np.float32)
    elif name == 'grain':
        rng = np.random.default_rng(7)
        v = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] for _ in range(6)]
    elif name == 'ebook': v = build_ebook()
    _static[name] = v
    return v

# ---------------------------------------------------------------- icons (drawn supersampled)
def icon(name, size, color='#FFFFFF', prog=1.0, angle=0.0):
    S = 4; n = size * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = tuple(int(v * 255) for v in hexc(color)) + (255,)
    lw = max(2, int(n * 0.085))
    if name == 'bag':
        d.rounded_rectangle((n * .18, n * .34, n * .82, n * .88), radius=n * .1, fill=c)
        d.arc((n * .34, n * .1, n * .66, n * .5), 180, 360, fill=c, width=lw)
    elif name == 'clock':
        d.ellipse((lw, lw, n - lw, n - lw), outline=c, width=lw)
        cx = cy = n / 2
        d.line((cx, cy, cx, cy - n * .28), fill=c, width=lw)
        a = math.radians(angle)
        d.line((cx, cy, cx + math.sin(a) * n * .22, cy - math.cos(a) * n * .22), fill=c, width=lw)
        d.ellipse((cx - lw, cy - lw, cx + lw, cy + lw), fill=c)
    elif name == 'snow':
        cx = cy = n / 2; R = n * .44
        for k in range(6):
            a = math.radians(k * 60 + 90)
            ex, ey = cx + math.cos(a) * R, cy - math.sin(a) * R
            d.line((cx, cy, ex, ey), fill=c, width=lw)
            for sgn in (-1, 1):
                bx, by = cx + math.cos(a) * R * .62, cy - math.sin(a) * R * .62
                b2 = a + sgn * math.radians(40)
                d.line((bx, by, bx + math.cos(b2) * R * .3, by - math.sin(b2) * R * .3), fill=c, width=lw)
    elif name == 'check':
        pts = [(n * .2, n * .52), (n * .42, n * .72), (n * .8, n * .3)]
        L1 = math.dist(pts[0], pts[1]); L2 = math.dist(pts[1], pts[2]); L = (L1 + L2) * prog
        w2 = int(n * .12)
        if L > 0:
            if L <= L1:
                q = L / L1; e = (lerp(pts[0][0], pts[1][0], q), lerp(pts[0][1], pts[1][1], q))
                d.line((pts[0], e), fill=c, width=w2)
            else:
                q = (L - L1) / L2; e = (lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q))
                d.line((pts[0], pts[1], e), fill=c, width=w2, joint='curve')
            for pt in [pts[0]]:
                d.ellipse((pt[0] - w2 / 2, pt[1] - w2 / 2, pt[0] + w2 / 2, pt[1] + w2 / 2), fill=c)
    elif name == 'arrow':
        d.line((n * .28, n * .72, n * .72, n * .28), fill=c, width=lw)
        d.line((n * .36, n * .28, n * .72, n * .28, n * .72, n * .64), fill=c, width=lw, joint='curve')
    elif name == 'ring':
        # prog arc
        R0 = lw / 2 + 2
        box = (R0, R0, n - R0, n - R0)
        d.ellipse(box, outline=c[:3] + (50,), width=lw)
        if prog > 0.002:
            d.arc(box, -90, -90 + 360 * prog, fill=c, width=lw)
            for ang in (-90, -90 + 360 * prog):
                a = math.radians(ang); rr = (n - 2 * R0) / 2
                px_, py_ = n / 2 + math.cos(a) * rr, n / 2 + math.sin(a) * rr
                d.ellipse((px_ - lw / 2, py_ - lw / 2, px_ + lw / 2, py_ + lw / 2), fill=c)
    im = im.resize((size, size), Image.LANCZOS)
    return to_el(im)

_ic = {}
def icon_c(*a, **k):
    key = (a, tuple(sorted(k.items())))
    if key not in _ic: _ic[key] = icon(*a, **k)
    return _ic[key]

def circle_el(d, color):
    return icon_c('_circ', 1) if False else _circle(d, color)
_cc = {}
def _circle(d, color):
    k = (d, color)
    if k not in _cc:
        S = 4; im = Image.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((0, 0, d * S - 1, d * S - 1), fill=tuple(int(v * 255) for v in hexc(color)) + (255,))
        _cc[k] = to_el(im.resize((d, d), Image.LANCZOS))
    return _cc[k]

def ring_outline(d, color, lw=4):
    k = ('ro', d, color, lw)
    if k not in _cc:
        S = 4; im = Image.new('RGBA', (d * S, d * S), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((lw * S / 2, lw * S / 2, d * S - lw * S / 2, d * S - lw * S / 2),
                                   outline=tuple(int(v * 255) for v in hexc(color)) + (255,), width=lw * S)
        _cc[k] = to_el(im.resize((d, d), Image.LANCZOS))
    return _cc[k]

def rrect_el(w, h, r, color):
    k = ('rr', w, h, r, color)
    if k not in _cc:
        m = rrect_mask(w, h, r); c = np.array(hexc(color), np.float32)
        _cc[k] = np.dstack([m[..., None] * c, m]).astype(np.float32)
    return _cc[k]

def app_icon(size=104):
    S = 4; n = size * S
    g = np.zeros((n, n, 3), np.float32)
    ys = np.linspace(0, 1, n)[:, None, None]
    g[:] = np.array(hexc('#FFB340')) * (1 - ys) + np.array(hexc('#FF5E1A')) * ys
    m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, n - 1, n - 1), radius=n * .23, fill=255)
    rgba = np.dstack([g * 255, np.asarray(m)]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    bag = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(bag); lw = int(n * .06)
    d.rounded_rectangle((n * .27, n * .4, n * .73, n * .8), radius=n * .07, fill=(255, 255, 255, 255))
    d.arc((n * .38, n * .2, n * .62, n * .52), 180, 360, fill=(255, 255, 255, 255), width=lw)
    im = Image.alpha_composite(im, bag)
    return im.resize((size, size), Image.LANCZOS)

# ---------------------------------------------------------------- composite cards (PIL -> el)
def pil_text(d, xy, txt, path, size, color, anchor='la'):
    d.text(xy, txt, font=font(path, size), fill=color, anchor=anchor)

_card = {}
def notif_card(title, body, when):
    k = (title, body, when)
    if k in _card: return _card[k]
    w, h = 940, 176
    S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ic = app_icon(104 * S); im.alpha_composite(ic, (28 * S, 36 * S))
    pil_text(d, (156 * S, 34 * S), 'DELIVERY', FTB, 25 * S, (110, 110, 115, 255))
    pil_text(d, ((w - 30) * S, 34 * S), when, FR, 25 * S, (110, 110, 115, 255), 'ra')
    pil_text(d, (156 * S, 68 * S), title, FTB, 35 * S, (29, 29, 31, 255))
    pil_text(d, (156 * S, 114 * S), body, FR, 30 * S, (58, 58, 60, 255))
    el = to_el(im.resize((w, h), Image.LANCZOS)); _card[k] = el
    return el

def receipt_card(day, amount):
    k = ('r', day, amount)
    if k in _card: return _card[k]
    w, h = 880, 150; S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((30 * S, 33 * S, 114 * S, 117 * S), fill=(44, 44, 46, 255))
    bag = icon('bag', 40 * S, '#FFFFFF')
    bi = Image.fromarray((np.dstack([bag[..., :3] / np.maximum(bag[..., 3:4], 1e-4), bag[..., 3:4]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA')
    im.alpha_composite(bi, (52 * S, 52 * S))
    pil_text(d, (140 * S, 36 * S), 'Pedido a domicilio', FTB, 37 * S, (255, 255, 255, 255))
    pil_text(d, (140 * S, 86 * S), day, FR, 29 * S, (142, 142, 147, 255))
    pil_text(d, ((w - 36) * S, h * S / 2), amount, FB, 44 * S, (255, 255, 255, 255), 'rm')
    el = to_el(im.resize((w, h), Image.LANCZOS)); _card[k] = el
    return el

def build_ebook():
    w, h = 600, 840; S = 2
    im = Image.new('RGBA', (w * S, h * S), (251, 246, 238, 255)); d = ImageDraw.Draw(im)
    # orange badge
    cx = w * S / 2
    d.ellipse((cx - 92 * S, 52 * S, cx + 92 * S, 236 * S), fill=(226, 98, 47, 255))
    pil_text(d, (cx, 146 * S), '100', FXB, 96 * S, (255, 255, 255, 255), 'mm')
    def fitted(txt, path, size, maxw):
        while font(path, size * S).getlength(txt) > maxw * S: size -= 2
        return size
    s1 = fitted('RECETAS', FXB, 112, 520); pil_text(d, (cx, 318 * S), 'RECETAS', FXB, s1 * S, (29, 29, 31, 255), 'mm')
    s2 = fitted('SALUDABLES', FXB, 80, 500); pil_text(d, (cx, 412 * S), 'SALUDABLES', FXB, s2 * S, (47, 125, 58, 255), 'mm')
    pil_text(d, (cx, 482 * S), 'PARA CONGELAR', FB, 50 * S, (29, 29, 31, 255), 'mm')
    d.rounded_rectangle((cx - 150 * S, 524 * S, cx + 150 * S, 530 * S), radius=3 * S, fill=(226, 98, 47, 255))
    pil_text(d, (cx, 568 * S), 'Prácticas, nutritivas y deliciosas', FR, 26 * S, (110, 110, 115, 255), 'mm')
    photo = Image.open(IMG1).convert('RGB').crop((0, 560, 1080, 1010))
    pw, ph = 520, 196
    sc = max(pw / photo.width, ph / photo.height)
    photo = photo.resize((int(photo.width * sc * S) + 1, int(photo.height * sc * S) + 1), Image.LANCZOS)
    ox = (photo.width - pw * S) // 2; oy = (photo.height - ph * S) // 2
    photo = photo.crop((ox, oy, ox + pw * S, oy + ph * S))
    pm = Image.new('L', (pw * S, ph * S), 0); ImageDraw.Draw(pm).rounded_rectangle((0, 0, pw * S - 1, ph * S - 1), radius=20 * S, fill=255)
    im.paste(photo, (40 * S, 612 * S), pm)
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    # spine shading + gloss
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    spine = np.clip(1 - xs / 0.05, 0, 1) * 0.22 + np.exp(-((xs - 0.055) / 0.006) ** 2) * -0.10
    a[..., :3] = np.clip(a[..., :3] * (1 - spine) + 0, 0, 1)
    gl = np.clip(1 - np.abs((xs * 1.0 + np.linspace(0, 1, h, dtype=np.float32)[:, None, None] * 0.6) - 0.55) / 0.35, 0, 1) * 0.06
    a[..., :3] = np.clip(a[..., :3] + gl, 0, 1)
    m = rrect_mask(w, h, 14)
    a[..., 3] = m
    a[..., :3] *= a[..., 3:4]
    return a.astype(np.float32)

# ---------------------------------------------------------------- captions
ACC = {'hook': '#FF9F0A', 'edu': '#30D158', 'pain': '#FF453A', 'cta': '#1E9E45'}
KEY = {'agotada', 'chatarra', 'tarde', 'congelar', 'porciones', 'semana', 'resuelta', 'nutrientes', 'dinero',
       'culpa', 'ebook', '100', 'recetas', 'saludables', 'vez', 'bien', 'casera'}

def mk(text, a, b, sec, hidden=False):
    words = text.split()
    wts = [len(w.strip('.,')) + 2.4 + (2.2 if w[-1] in '.,' else 0) for w in words]
    tot = sum(wts); out = []; t = a
    for w, wt in zip(words, wts):
        d = (b - a) * wt / tot
        out.append(dict(w=w, t0=t, t1=t + d, sec=sec, hidden=hidden)); t += d
    return out

SEGS = [
    mk('Llegas a casa agotada y terminas pidiendo comida chatarra.', 0.15, 2.20, 'hook'),
    mk('Otra vez.', 2.25, 2.85, 'hook', True),
    mk('No es falta de voluntad, es falta de planificación.', 3.10, 6.30, 'edu', True),
    mk('Cocinar una sola tarde y congelar porciones', 6.50, 9.90, 'edu'),
    mk('te deja la semana resuelta,', 10.00, 11.90, 'edu'),
    mk('y la comida casera congelada conserva casi todos sus nutrientes.', 12.05, 14.85, 'edu'),
    mk('Cada pedido a domicilio es dinero que se va', 15.40, 18.30, 'pain'),
    mk('y culpa que se queda.', 18.70, 20.80, 'pain'),
    mk('En mi ebook tienes 100 recetas saludables listas para congelar.', 23.25, 26.30, 'cta'),
    mk('Cocina una vez, come bien toda la semana.', 26.50, 28.40, 'cta'),
    mk('Link en mi bio.', 28.60, 29.80, 'cta', True),
]
WORDS = [w for s in SEGS for w in s]
S2W = SEGS[2]

import re, json
def syl(w):
    w = w.lower().replace('100', 'cien')
    return max(1, len(re.findall('[aeiouáéíóúü]+', w)))

def vo2new(v): return v - 1.0 if v < 23.35 else v + 0.3
VO = [('Llegas a casa agotada y terminas pidiendo comida chatarra.', 1.34, 4.62, 'hook', False),
      ('Otra vez.', 5.08, 5.61, 'hook', True),
      ('No es falta de voluntad,', 6.46, 7.57, 'edu', True),
      ('es falta de planificación.', 7.97, 9.32, 'edu', True),
      ('Cocinar una sola tarde', 10.11, 11.35, 'edu', False),
      ('y congelar porciones te deja la semana resuelta,', 11.65, 14.11, 'edu', False),
      ('y la comida casera congelada conserva casi todos sus nutrientes.', 14.69, 17.99, 'edu', False),
      ('Cada pedido a domicilio es dinero', 18.98, 20.76, 'pain', False),
      ('que se va', 21.01, 21.50, 'pain', False),
      ('y culpa que se queda.', 22.10, 23.09, 'pain', False),
      ('En mi ebook tienes 100 recetas saludables listas para congelar.', 23.78, 27.28, 'cta', False),
      ('Cocina una vez,', 27.89, 28.90, 'cta', False),
      ('come bien toda la semana.', 29.23, 30.71, 'cta', False),
      ('Link en mi bio.', 31.36, 32.28, 'cta', True)]
NSEGS = []
for txt, a, b, sec, hid in VO:
    a, b = vo2new(a), vo2new(b)
    ws = txt.split(); wts = [syl(w) + 0.35 for w in ws]; tot = sum(wts); t = a; out = []
    for w, wt in zip(ws, wts):
        d = (b - a) * wt / tot
        out.append(dict(w=w, t0=t, t1=t + d, sec=sec, hidden=hid)); t += d
    NSEGS.append(out)
NWORDS = [w for sg in NSEGS for w in sg]
assert [w['w'] for w in NWORDS] == [w['w'] for w in WORDS], 'word mismatch'
ANCH = [(0.0, 0.0)]
_k = 0
for sg in NSEGS:
    i0, i1 = _k, _k + len(sg) - 1; _k += len(sg)
    ANCH.append((NWORDS[i0]['t0'], WORDS[i0]['t0']))
    ANCH.append((NWORDS[i1]['t1'], WORDS[i1]['t1']))
ANCH.append((DUR, 31.0))
# keep transitions between pain and CTA: extra anchor at end of "queda"
qn = [w for w in NWORDS if w['w'] == 'queda.'][0]; qo = [w for w in WORDS if w['w'] == 'queda.'][0]
ANCH = sorted(set(ANCH))
_f = []
for an_, ao_ in ANCH:
    while _f and (ao_ <= _f[-1][1] + 0.02 or an_ <= _f[-1][0] + 0.02): _f.pop()
    _f.append((an_, ao_))
ANCH = _f
AN = np.array([a for a, _ in ANCH]); AO = np.array([b for _, b in ANCH])
assert np.all(np.diff(AN) > 0) and np.all(np.diff(AO) > 0), 'non-monotonic'
_TG = np.arange(0, DUR + 0.001, 1 / FPS)
_WG = np.interp(_TG, AN, AO)
_sl = np.gradient(_WG); _sl = np.convolve(np.pad(_sl, 9, mode='edge'), np.ones(19) / 19, 'same')[9:-9]
_WS = np.cumsum(_sl); _WS = _WS - _WS[0]
# re-anchor drift: blend so endpoints match exactly at each anchor via correction curve
_corr = np.interp(_TG, AN, AO) - _WS
_corr = np.convolve(np.pad(_corr, 6, mode='edge'), np.ones(13) / 13, 'same')[6:-6]
_WS = np.maximum.accumulate(_WS + _corr)
def warp(tn): return float(np.interp(tn, _TG, _WS))
def unwarp(to): return float(np.interp(to, AO, AN))

CHUNKS = []
for s_ in NSEGS:
    if s_[0]['hidden']: continue
    cur = []
    for i, w in enumerate(s_):
        cur.append(w)
        nchar = sum(len(x['w']) + 1 for x in cur)
        nxt = s_[i + 1] if i + 1 < len(s_) else None
        brk = w['w'][-1] in '.,' or len(cur) >= 3 or nchar >= 16 or \
            (nxt is not None and nchar + len(nxt['w']) > 19)
        if brk or nxt is None:
            CHUNKS.append(cur); cur = []
for i, c in enumerate(CHUNKS):
    nxt = CHUNKS[i + 1][0]['t0'] if i + 1 < len(CHUNKS) else 99
    c_end = min(nxt, c[-1]['t1'] + 0.45)
    for w in c: w['cend'] = c_end

CAP_SIZE = 76
CAP_Y = 1440  # v2: una sola franja segura para todo el vídeo (antes 1390 / 1450)
# v2: colores de pastilla más oscuros para que el texto blanco contraste siempre
PILL = {'hook': '#F08A00', 'edu': '#1E9E45', 'pain': '#E5322B', 'cta': '#1E9E45'}

def draw_captions(F, t, to=None):
    for c in CHUNKS:
        st = c[0]['t0']; en = c[0]['cend']
        if not (st - 0.05 <= t < en + 0.06): continue
        sec = c[0]['sec']
        dark = sec == 'cta'
        base = '#1D1D1F' if dark else '#FFFFFF'
        sp = CAP_SIZE * 0.30
        widths = [text_w(w['w'], FB, CAP_SIZE) for w in c]
        total = sum(widths) + sp * (len(c) - 1)
        x = W / 2 - total / 2
        y = CAP_Y
        q = p(t, en - 0.1, 0.14, eo_cubic)
        # placa de fondo (vidrio oscuro sobre vídeo, vidrio claro en el CTA)
        pa = spring(t, st - 0.06, 0.5, 0.8)
        pop = clamp(p(t, st - 0.06, 0.18)) * (1 - q)
        if pop > 0.01:
            # la placa crece hacia la derecha a medida que aparecen las palabras
            rev = sum((ww + sp) * p(t, w['t0'] - 0.06, 0.28, eo_cubic) for w, ww in zip(c, widths)) - sp
            rev = max(rev, widths[0] * clamp(pa))
            ph = CAP_SIZE * 1.55; pw = rev + 64
            pcx = x - 32 + pw / 2
            if dark:
                glass(F, pcx, y + 2, pw, ph, ph / 2, pop, '#FFFFFF', 0.78, 24, 0.5, 0.18)
            else:
                glass(F, pcx, y + 2, pw, ph, ph / 2, pop, '#0B0B0D', 0.52, 26, 0.16, 0.0)
        for w, ww in zip(c, widths):
            pi = p(t, w['t0'] - 0.04, 0.30, eo_quint)
            if pi <= 0: x += ww + sp; continue
            key = w['w'].strip('.,').lower() in KEY
            active = w['t0'] <= t < w['t1'] + 0.05
            bump = math.sin(math.pi * clamp((t - w['t0']) / max(0.2, w['t1'] - w['t0']))) if active else 0
            s = (0.88 + 0.12 * pi) * (1 + 0.05 * bump)
            op = pi * (1 - q)
            dy = (1 - pi) * 26 - q * 14
            bl = (1 - pi) * 6 + q * 5
            cx = x + ww / 2; cy = y + dy
            col = base
            if key:
                # pastilla de color detrás de la palabra clave: entra con spring
                kp = spring(t, w['t0'] - 0.02, 0.45, 0.62)
                if kp > 0:
                    bw = (ww + 30) * lerp(0.6, 1, clamp(kp)); bh = CAP_SIZE * 1.18
                    place(F, rrect_el(int(bw) // 6 * 6, int(bh), int(bh * 0.32), PILL[sec]), cx, y + 4,
                          s * lerp(0.85, 1, min(kp, 1.08)), op * clamp(kp * 1.5), rot=-1.5 * clamp(kp))
                    col = '#FFFFFF'
            el = text_el(w['w'], FB, CAP_SIZE, col)
            place(F, el, cx, cy, s, op, bl)
            x += ww + sp

# ---------------------------------------------------------------- scenes
def S1(t):
    lt = t
    z = 1.04 + 0.08 * eio_sine(clamp(t / 3.4))
    F = clipf(V2, 0.0, 3.6, lt, z, 0, -20)
    dk = p(t, 2.2, 0.5)
    F = grade(F, 0.62 - 0.12 * dk, 1.08, 0.55, -0.04)
    F = vignette(F, 0.75)
    # notification stack
    cards = [('Pedido entregado', 'Pizza familiar + refresco', 'hace 2 días', 0.30),
             ('Pedido entregado', 'Sushi mix 24 piezas', 'ayer', 0.95),
             ('Tu pedido va en camino', 'Hamburguesa doble + papas · 25 min', 'ahora', 1.55)]
    arr = [spring(t, c[3], 0.7, 0.8) for c in cards]
    dimc = p(t, 2.2, 0.45)
    for i in range(len(cards) - 1, -1, -1):
        pass
    order = []
    for i, c in enumerate(cards):
        if t < c[3]: continue
        depth = sum(arr[j] for j in range(i + 1, len(cards)))
        order.append((depth, i))
    for depth, i in sorted(order, reverse=True):
        c = cards[i]; a = arr[i]
        s = (1 - 0.055 * depth) * lerp(0.92, 1.0, clamp(a))
        cy = lerp(-140, TOP, a) + 30 * depth
        op = clamp(p(t, c[3], 0.25)) * clamp(1 - 0.28 * depth) * (1 - 0.45 * dimc)
        bl = 1.2 * depth + 5 * dimc
        cs = s * (1 - 0.04 * dimc)
        glass(F, W / 2, cy, 940 * cs, 176 * cs, 44 * cs, op, '#F2F2F7', 0.74, 28, 0.5, 0.25)
        place(F, notif_card(*c[:3]), W / 2, cy, cs, op, bl)
    # badge
    if t > 1.9:
        b = spring(t, 1.9, 0.5, 0.6)
        place(F, circle_el(58, '#FF3B30'), W / 2 + 452, TOP - 82, b, clamp(b) * (1 - 0.4 * dimc))
        place(F, text_el('3', FB, 34, '#FFFFFF'), W / 2 + 452, TOP - 84, b, clamp(b) * (1 - 0.4 * dimc))
    # "Otra vez."
    if t > 2.2:
        sp_ = spring(t, 2.22, 0.55, 0.7)
        el = text_el('Otra vez.', FXB, 176, '#FFFFFF')
        place(F, text_el('Otra vez.', FXB, 176, '#000000', shadow=22), W / 2, 980, lerp(1.35, 1, sp_), 0.5 * clamp(sp_ * 1.5))
        place(F, el, W / 2, 970, lerp(1.35, 1, sp_), clamp(p(t, 2.22, 0.2)), (1 - clamp(sp_)) * 18)
    return F

def S2(t):
    F = static('light').copy()
    drift = 1 + 0.025 * eio_sine(clamp((t - 3.0) / 3.6))
    starts = [S2W[0]['t0'], S2W[4]['t0'], S2W[5]['t0'], S2W[8]['t0']]
    lines = [('No es falta de', FSB, 86, '#1D1D1F', None, 690),
             ('voluntad,', FXB, 164, '#A1A1A6', None, 840),
             ('es falta de', FSB, 86, '#1D1D1F', None, 1000),
             ('planificación.', FXB, 150, None, ('#30D158', '#00A0B0'), 1150)]
    for (txt, fp, sz, col, gr, y), st in zip(lines, starts):
        while text_w(txt, fp, sz) > 960: sz -= 2
        pi = p(t, st - 0.05, 0.7, eo_expo)
        if pi <= 0: continue
        el = text_el(txt, fp, sz, col or '#000000', grad=gr)
        yy_ = H / 2 + (y - H / 2) * drift
        place(F, el, W / 2, yy_ + (1 - pi) * 50, drift * (0.94 + 0.06 * pi), clamp(pi * 1.3), (1 - pi) * 16)
        if txt.startswith('voluntad'):
            sk = p(t, starts[2] - 0.35, 0.5, eo_cubic)
            if sk > 0:
                wl = text_w(txt, fp, sz) * drift + 30
                L = int(max(14, wl * sk))
                bar = rrect_el(L, 14, 7, '#FF3B30')
                x0 = W / 2 - wl / 2
                place(F, bar, x0 + L / 2, yy_ + 14, 1, 0.95)
    return F

def S3(t):
    if t < 8.25:
        lt = t - 6.4 + 0.0
        F = clipf(V1, 3.6, 2.4, lt, 1.06 + 0.05 * (lt / 2.2), 0, 0)
    else:
        lt = t - 8.25
        F = clipf(V1, 12.9, 2.6, lt, 1.1 - 0.04 * (lt / 1.9), 0, -10)
        if t < 8.55:
            A = clipf(V1, 3.6, 2.4, t - 6.4, 1.06 + 0.05 * ((t - 6.4) / 2.2))
            x = eio((t - 8.25) / 0.3)
            F = A * (1 - x) + F * x
    F = filmic(grade(F, 1.04, 1.06, 1.04, 0.0), 0.4, 1.08, 0.02)
    F = vignette(F, 0.35)
    # pill
    a1 = spring(t, 6.75, 0.65, 0.78)
    mph = p(t, 8.2, 0.55, eio)
    ex = p(t, 9.75, 0.3, eio)
    if a1 > 0:
        lab1 = text_el('1 tarde de cocina', FTB, 42, '#1D1D1F')
        lab2 = text_el('Porciones para 7 días', FTB, 42, '#1D1D1F')
        w1 = lab1.shape[1] + 56 + 70; w2 = lab2.shape[1] + 56 + 70
        pw = lerp(w1, w2, mph); ph = 112
        s = lerp(0.85, 1, a1) * (1 - 0.06 * ex)
        cy = lerp(TOP - 100, TOP, a1) - 30 * ex
        op = clamp(p(t, 6.75, 0.25)) * (1 - ex)
        glass(F, W / 2, cy, pw * s, ph * s, 56 * s, op, '#FFFFFF', 0.72, 26, 0.6, 0.22)
        left = W / 2 - pw * s / 2 + 34 * s
        ang = (t - 6.75) * 360 * 0.9
        o1 = op * (1 - mph); o2 = op * mph
        if o1 > 0.01:
            ic = icon('clock', 48, '#FF9F0A', angle=ang)
            place(F, ic, left + 24 * s, cy, s, o1, mph * 8)
            place(F, lab1, left + 48 * s + 18 * s + lab1.shape[1] / 2 * s, cy, s, o1, mph * 8)
        if o2 > 0.01:
            ic = icon_c('snow', 48, '#0A84FF')
            place(F, ic, left + 24 * s, cy, s, o2, (1 - mph) * 8, rot=(1 - mph) * -60)
            place(F, lab2, left + 48 * s + 18 * s + lab2.shape[1] / 2 * s, cy, s, o2, (1 - mph) * 8)
    return F

DAYS = 'LMXJVSD'
def calendar(F, t, cx, cy, t_in, t_fill, step, t_out, title='Tu semana', done='Resuelta', s0=1.0):
    a = spring(t, t_in, 0.7, 0.78)
    if a <= 0: return
    ex = p(t, t_out, 0.3, eio)
    s = lerp(0.88, 1, a) * s0 * (1 - 0.05 * ex)
    op = clamp(p(t, t_in, 0.25)) * (1 - ex)
    cyy = cy + (1 - a) * 80 - 30 * ex
    if op <= 0.01: return
    glass(F, cx, cyy, 900 * s, 236 * s, 50 * s, op, '#FFFFFF', 0.74, 28, 0.6, 0.22)
    tl = text_el(title, FTB, 32, '#6E6E73')
    place(F, tl, cx + (-410 + tl.shape[1] / 2) * s, cyy - 72 * s, s, op)
    dn = p(t, t_fill + step * 7 + 0.05, 0.4, eo_cubic)
    if dn > 0:
        dl = text_el(done, FB, 34, '#1E9E45')
        place(F, dl, cx + (410 - dl.shape[1] / 2) * s - (1 - dn) * 20, cyy - 72 * s, s, op * dn, (1 - dn) * 6)
    for i, ch in enumerate(DAYS):
        dx = (-354 + i * 118) * s
        ccx, ccy = cx + dx, cyy + 34 * s
        f = spring(t, t_fill + i * step, 0.45, 0.6)
        place(F, ring_outline(96, '#D1D1D6', 3), ccx, ccy, s, op * (1 - clamp(f)))
        lt = text_el(ch, FTB, 36, '#8E8E93')
        place(F, lt, ccx, ccy - 2 * s, s * (1 - 0.3 * clamp(f)), op * (1 - clamp(f * 1.6)))
        if f > 0:
            place(F, circle_el(96, '#30D158'), ccx, ccy, s * f, op)
            ck = icon('check', 64, '#FFFFFF', prog=p(t, t_fill + i * step + 0.08, 0.3, eo_cubic))
            place(F, ck, ccx, ccy, s, op)

def S4(t):
    lt = t - 9.85
    img = static('img1')
    F = fit(img, 1.02 + 0.07 * eio_sine(clamp(lt / 2.5)), 0, 40 - 50 * clamp(lt / 2.5))
    F = filmic(F, 0.3, 1.04, 0.015)
    F = vignette(F, 0.3)
    calendar(F, t, W / 2, TOP + 20, 10.05, 10.35, 0.15, 11.85)
    return F

def S5(t):
    if t < 13.75:
        F = static('img2_bg').copy()
        a = spring(t, 11.95, 0.8, 0.82)
        card = static('img2_card')
        drift = 0.03 * clamp((t - 12) / 1.8)
        x = p(t, 13.4, 0.35, eio)
        s = lerp(0.86, 0.96, a) + drift + x * 0.25
        place(F, shadow_el(card.shape[1], card.shape[0], 52, 40), W / 2, 1000 + (1 - a) * 500 + 30, s, 0.35 * clamp(a))
        place(F, card, W / 2, 990 + (1 - a) * 500, s, clamp(a * 1.4))
        if x > 0:
            B = clipf(V3, 6.0, 2.4, t - 13.4, 1.12 - 0.06 * clamp((t - 13.4) / 1.8))
            B = filmic(grade(B, 1.02, 1.04, 1.0, 0.0), 0.35, 1.06, 0.02)
            F = F * (1 - x) + B * x
    else:
        F = clipf(V3, 6.0, 2.4, t - 13.4, 1.12 - 0.06 * clamp((t - 13.4) / 1.8))
        F = filmic(grade(F, 1.02, 1.04, 1.0, 0.0), 0.35, 1.06, 0.02)
    F = vignette(F, 0.3)
    # nutrient card
    a = spring(t, 12.25, 0.7, 0.78)
    ex = p(t, 14.75, 0.3, eio)
    op = clamp(p(t, 12.25, 0.25)) * (1 - ex)
    if a > 0 and op > 0.01:
        s = lerp(0.88, 1, a) * (1 - 0.05 * ex)
        cy = TOP + 20 + (1 - a) * -80
        glass(F, W / 2, cy, 900 * s, 250 * s, 56 * s, op, '#FFFFFF', 0.76, 28, 0.6, 0.22)
        pr = 0.92 * p(t, 12.6, 1.6, eo_cubic)
        ring = icon('ring', 170, '#30D158', prog=pr)
        rcx = W / 2 - 300 * s
        place(F, ring, rcx, cy, s, op)
        place(F, icon_c('snow', 62, '#0A84FF'), rcx, cy, s, op, rot=-(t - 12.25) * 20)
        t1 = text_el('Nutrientes', FB, 60, '#1D1D1F')
        t2 = text_el('se conservan al congelar', FR, 34, '#6E6E73')
        lx = W / 2 - 170 * s
        place(F, t1, lx + t1.shape[1] / 2 * s, cy - 30 * s, s, op)
        place(F, t2, lx + t2.shape[1] / 2 * s, cy + 36 * s, s, op)
    return F

RECEIPTS = [('Lunes · 21:47', 14.90, 15.45), ('Martes · 22:10', 18.50, 16.15), ('Miércoles · 20:58', 12.90, 16.75),
            ('Jueves · 21:32', 21.30, 17.25), ('Viernes · 22:41', 16.70, 17.65)]
def S6(t):
    F = static('dark').copy()
    glow = 0.10 + 0.10 * p(t, 15.3, 3.0) + 0.12 * p(t, 18.7, 1.4) - 0.22 * p(t, 20.9, 0.6)
    F += static('redglow') * (np.array(hexc('#FF2D20'), np.float32) * max(0, glow))
    g = static('grain')[int(t * FPS) % 6]
    F += g * 0.018
    np.clip(F, 0, 1, out=F)
    dim = p(t, 18.7, 0.6, eio)
    out = p(t, 20.85, 0.6, eio)
    total = 0.0
    for i, (day, amt, st) in enumerate(RECEIPTS):
        a = spring(t, st, 0.62, 0.74)
        if a <= 0: continue
        total += amt * p(t, st + 0.08, 0.55, eo_cubic)
        y = RY0 + i * RSP
        op = clamp(p(t, st, 0.22)) * (1 - 0.6 * dim) * (1 - out)
        if op <= 0.01: continue
        s = lerp(0.9, 1, a) * (1 - 0.04 * dim) * RS
        cy = y + (1 - a) * 90 + 40 * out
        bl = (1 - clamp(a)) * 8 + 3 * dim + 10 * out
        glass(F, W / 2, cy, 880 * s, 150 * s, 36 * s, op, '#FFFFFF', 0.07, 24, 0.16, 0.0)
        place(F, receipt_card(day, f'−${amt:.2f}'), W / 2, cy, s, op, bl)
    if t > 15.5:
        ta = p(t, 15.5, 0.5)
        lab = text_el('Esta semana', FM, 36, '#8E8E93')
        o = ta * (1 - out)
        place(F, lab, W / 2, 1195, 1, o)
        final = f'−${sum(r[1] for r in RECEIPTS):.2f}'
        cur = f'−${total:.2f}'
        fw = text_w(final, FXB, 150)
        el = text_el(cur, FXB, 150, '#FF453A')
        x0 = W / 2 - fw / 2
        pulse = 1 + 0.03 * math.sin(math.pi * clamp((t - 18.7) / 0.6)) if t > 18.7 else 1
        place(F, el, x0 + el.shape[1] / 2 - 6, 1300, pulse * (1 + 0.04 * out), o, 10 * out)
    hope = p(t, 21.0, 1.1, eio)
    if hope > 0:
        F = F * (1 - hope) + mesh_bg(t, '#050807', HOPE_BLOBS) * hope
        F += g * 0.018 * hope
    if t > 21.3:
        a = p(t, 21.35, 0.8, eo_expo)
        e1 = text_el('Hay una forma ', FSB, 84, '#FFFFFF')
        e2 = text_el('mejor.', FXB, 84, grad=('#30D158', '#7CE495'))
        tw = e1.shape[1] + e2.shape[1] - 12
        x0 = W / 2 - tw / 2; yy_ = 940 + (1 - a) * 40; sc = 0.95 + 0.05 * a
        place(F, e1, x0 + e1.shape[1] / 2, yy_, sc, a, (1 - a) * 14)
        b2 = p(t, 21.7, 0.7, eo_expo)
        place(F, e2, x0 + e1.shape[1] - 12 + e2.shape[1] / 2, yy_ + (1 - b2) * 30, sc * lerp(1.15, 1, b2), b2, (1 - b2) * 14)
    return F

def S7(t):
    lt = t - 22.8
    F = mesh_bg(t, '#F7F2EA', CTA_BLOBS)
    F += static('grain')[int(t * FPS) % 6] * 0.012
    book = static('ebook')
    a = spring(t, 23.05, 0.95, 0.78)
    mv = p(t, 26.35, 0.8, eio)
    fy = math.sin((t - 23) * 1.6) * 8
    cy = lerp(1350, 860, a) + fy + lerp(0, -230, mv)
    s = lerp(0.8, 1.0, clamp(a)) * lerp(1.0, 0.74, mv) * (1 + 0.035 * p(t, 28.6, 2.4, eio_sine))
    ry = lerp(-38, -14, a) + 5 * math.sin((t - 23) * 0.9) + 6 * mv
    rx = 3 * math.sin((t - 23) * 0.7)
    op = clamp(p(t, 23.0, 0.35))
    if op > 0:
        place(F, shadow_el(600, 840, 14, 50), W / 2 + 30 * s, cy + 50 * s, s * 1.02, 0.45 * op)
        place_persp(F, book, W / 2, cy, s, ry, rx, op, (1 - clamp(a)) * 10)
    # chips
    ex = p(t, 26.25, 0.35, eio)
    c1 = spring(t, 24.15, 0.6, 0.7)
    if c1 > 0 and ex < 1:
        n = int(round(100 * p(t, 24.25, 1.3, eo_cubic)))
        lab = text_el(f'+{n} recetas', FB, 42, '#1D1D1F')
        lw_ = text_w('+100 recetas', FB, 42)
        cw, ch = lw_ + 70, 104
        cx, cyy = 790, 520 + (1 - c1) * 40
        so = lerp(0.6, 1, c1) * (1 - 0.1 * ex); o = clamp(c1 * 1.5) * (1 - ex)
        glass(F, cx, cyy, cw * so, ch * so, 52 * so, o, '#FFFFFF', 0.8, 26, 0.7, 0.25)
        place(F, lab, cx - (lw_ / 2 - lab.shape[1] / 2 + 6) * so, cyy, so, o, (1 - clamp(c1)) * 6)
    c2 = spring(t, 25.15, 0.6, 0.7)
    if c2 > 0 and ex < 1:
        lab = text_el('Listas para congelar', FTB, 38, '#1D1D1F')
        cw, ch = lab.shape[1] + 56 + 60, 100
        cx, cyy = 330, 1300 + (1 - c2) * 40
        so = lerp(0.6, 1, c2) * (1 - 0.1 * ex); o = clamp(c2 * 1.5) * (1 - ex)
        glass(F, cx, cyy, cw * so, ch * so, 50 * so, o, '#FFFFFF', 0.8, 26, 0.7, 0.25)
        left = cx - cw * so / 2 + 30 * so
        place(F, icon_c('snow', 44, '#0A84FF'), left + 22 * so, cyy, so, o, rot=-(t - 25) * 30)
        place(F, lab, left + 44 * so + 16 * so + lab.shape[1] / 2 * so, cyy, so, o)
    # week calendar
    calendar(F, t, W / 2, 1210, 26.55, 26.8, 0.11, 28.35, 'Toda la semana', 'Lista')
    # CTA button
    b = spring(t, 28.55, 0.65, 0.68)
    if b > 0:
        press = math.sin(math.pi * clamp((t - 29.95) / 0.3)) if t > 29.95 else 0
        s = lerp(0.7, 1, b) * (1 - 0.045 * press)
        o = clamp(p(t, 28.55, 0.25))
        bw, bh = 700, 156
        cy = 1250 + (1 - b) * 60
        place(F, shadow_el(bw, bh, 78, 30), W / 2, cy + 26, s, 0.35 * o)
        # v2: halo verde que "respira" en bucle para que el final no quede quieto
        if t > 30.2:
            for k in range(3):
                ph_ = ((t - 30.2) / 1.05 - k / 3) % 1.0
                if t - 30.2 < k * 0.35: continue
                place(F, rrect_el(bw, bh, 78, '#30D158'), W / 2, cy, s * (1 + 0.16 * eo_cubic(ph_)),
                      o * 0.32 * (1 - ph_) ** 2)
            s *= 1 + 0.025 * math.sin((t - 30.2) * 2 * math.pi / 1.05)
        place(F, rrect_el(bw, bh, 78, '#1D1D1F'), W / 2, cy, s, o)
        # shimmer
        sh = p(t, 29.15, 0.75, eio)
        if 0 < sh < 1:
            band = np.zeros((bh, bw, 4), np.float32)
            xs = np.arange(bw, dtype=np.float32)[None, :] + np.arange(bh, dtype=np.float32)[:, None] * 0.5
            c = lerp(-200, bw + 200, sh)
            v = np.exp(-((xs - c) / 70) ** 2) * 0.22 * rrect_mask(bw, bh, 78)
            band[..., :3] = v[..., None]; band[..., 3] = v
            place(F, band, W / 2, cy, s, o)
        lab = text_el('Link en mi bio', FSB, 54, '#FFFFFF')
        tot = lab.shape[1] + 20 + 50
        lx = W / 2 - tot / 2 * s
        place(F, lab, lx + lab.shape[1] / 2 * s, cy - 2 * s, s, o)
        ar = icon_c('arrow', 50, '#30D158')
        nud = 6 * math.sin((t - 28.6) * 5) if t > 29 else 0
        place(F, ar, lx + (lab.shape[1] + 20 + 25) * s + nud * 0.7, cy - nud * 0.7, s, o)
        # ripple
        if t > 29.95:
            r = p(t, 29.95, 0.6, eo_cubic)
            ring = ring_outline(200, '#FFFFFF', 6)
            place(F, ring, W / 2 + 120, cy + 10, 0.2 + 1.2 * r, (1 - r) * 0.8)
        # top label
        tl = text_el('100 recetas · descarga inmediata', FM, 32, '#3A3A3C')
        place(F, tl, W / 2, cy + 132, 1, o * p(t, 28.9, 0.5), (1 - p(t, 28.9, 0.5)) * 6)
    return F

# ---------------------------------------------------------------- timeline
def frame(tn):
    t = warp(tn)
    if t < 2.85:
        F = S1(t)
    elif t < 3.35:
        x = eio((t - 2.85) / 0.5)
        A = scale_frame(S1(t), 1 + 0.14 * x, 26 * x)
        B = scale_frame(S2(t), 0.96 + 0.04 * x)
        F = A * (1 - x) + B * x
    elif t < 6.15:
        F = S2(t)
    elif t < 6.8:
        x = p(t, 6.15, 0.65, eo_expo)
        A = scale_frame(S2(t), 1 + 0.08 * x, 18 * x)
        A = A * (1 - 0.5 * x) + 0.5 * x * np.array(hexc('#F5F5F7'), np.float32)
        k = lerp(0.36, 1.0, x)
        B = scale_frame(S3(t), k)
        F = A
        cw, ch = int(round(W * k)), int(round(H * k))
        r = lerp(64, 0, x)
        place(F, shadow_el(cw, ch, r, 40), W / 2, H / 2 + 30, 1, 0.3 * (1 - x))
        m = rrect_mask(cw, ch, r)
        x0 = (W - cw) // 2; y0 = (H - ch) // 2
        mm = m[..., None] * clamp((t - 6.15) / 0.12)
        F[y0:y0 + ch, x0:x0 + cw] = F[y0:y0 + ch, x0:x0 + cw] * (1 - mm) + B[y0:y0 + ch, x0:x0 + cw] * mm
    elif t < 9.85:
        F = S3(t)
    elif t < 10.2:
        x = eio((t - 9.85) / 0.35)
        A = scale_frame(S3(t), 1 + 0.12 * x, 20 * x)
        B = scale_frame(S4(t), 1.1 - 0.1 * x, 20 * (1 - x))
        F = A * (1 - x) + B * x
    elif t < 11.95:
        F = S4(t)
    elif t < 12.3:
        x = eio((t - 11.95) / 0.35)
        A = scale_frame(S4(t), 1 + 0.06 * x, 22 * x)
        F = A * (1 - x) + S5(t) * x
    elif t < 14.85:
        F = S5(t)
    elif t < 15.35:
        x = eio((t - 14.85) / 0.5)
        A = scale_frame(S5(t), 1 + 0.1 * x, 26 * x) * (1 - 0.8 * x)
        F = A * (1 - x) + S6(t) * x
    elif t < 22.75:
        F = S6(t)
    elif t < 23.25:
        x = eio((t - 22.75) / 0.5)
        A = scale_frame(S6(t), 1 + 0.06 * x, 20 * x)
        B = scale_frame(S7(t), 1.06 - 0.06 * x, 20 * (1 - x))
        F = A * (1 - x) + B * x
        F = F + math.sin(math.pi * x) * 0.25
    else:
        F = S7(t)
    F = np.ascontiguousarray(F, dtype=np.float32)
    draw_captions(F, tn, t)
    return np.clip(F, 0, 1)

def to8(F): return (F * 255 + 0.5).astype(np.uint8)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'anchors':
        json.dump({'an': _TG.tolist(), 'ao': _WS.tolist()}, open('anchors_v2.json', 'w')); print(ANCH)
    elif mode == 'stills':
        os.makedirs('stills', exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts)
            Image.fromarray(to8(frame(t))).save(f'stills/t{t:05.2f}.jpg', quality=88)
    else:
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        tmp = out.replace('.mp4', '.part.mp4')
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                               '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for i in range(a, b):
            pr.stdin.write(to8(frame(i / FPS)).tobytes())
            if i % 60 == 0: print(out, i, flush=True)
        pr.stdin.close(); rc = pr.wait()
        if rc == 0: os.replace(tmp, out)
