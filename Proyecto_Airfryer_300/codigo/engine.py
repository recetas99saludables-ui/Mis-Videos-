import numpy as np, cv2, subprocess, sys, math, os
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
FB = FD + 'InterDisplay-Bold.otf'; FSB = FD + 'InterDisplay-SemiBold.otf'; FXB = FD + 'InterDisplay-ExtraBold.otf'
FBL = FD + 'InterDisplay-Black.otf'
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

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)[..., None]
VIG = np.clip(VIG, 0, 1).astype(np.float32)
def vignette(F, k):
    F *= (1 - k * VIG); return F

def load_img(path, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    return np.asarray(im).astype(np.float32) / 255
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
