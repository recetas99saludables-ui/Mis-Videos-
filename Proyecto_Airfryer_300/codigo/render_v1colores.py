"""Video 2: 300 recetas para Airfryer. Animacion directamente en tiempo de voz (sin time-warp)."""
import sys, os, json, re, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *

DUR = 33.0
TOP = 400                      # todo cabe en 9:16 y en el recorte 4:5 (y 285-1635)
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fuentes') + '/'
V1 = SRC + 'video_1.mp4'; V2 = SRC + 'video_2.mp4'; V3 = SRC + 'video_3.mp4'
IMB = SRC + 'img_banner.jpg'; IMQ = SRC + 'img_cuadrada.jpg'; IMP = SRC + 'img_portada.jpg'

ORANGE = '#FF8A1F'
ACC = {'hook': '#FF9F0A', 'edu': '#30D158', 'pain': '#FF453A', 'cta': '#F2700E'}

# ---------------------------------------------------------------- voz -> tiempo de video
def tv(v): return v - 1.0 if v < 23.8 else v - 0.6     # recorte 1.0 s + pausa 0.4 s antes del CTA

# tramos de habla (silencedetect) + nucleos silabicos detectados (picos de energia 300-2500 Hz)
# '*' = palabra oculta en subtitulos (la dice la tipografia grande)
VO = [
    ('Si tu airfryer solo ve', 'hook', 1.307, 2.557, [1.42, 1.50, 1.65, 1.78, 1.87, 2.03, 2.16, 2.27, 2.44]),
    ('nuggets y papas, te estás perdiendo *lo *mejor.', 'hook', 3.091, 5.745,
     [3.20, 3.38, 3.48, 3.54, 3.75, 3.94, 4.32, 4.39, 4.58, 4.84, 4.96, 5.20, 5.27, 5.42, 5.57]),
    ('*Se *puede *preparar *desayuno,', 'edu', 6.161, 7.44, [6.21, 6.37, 6.55, 6.73, 6.90, 7.10, 7.27, 7.35]),
    ('*almuerzo, *cena, *snacks *y *postres', 'edu', 8.036, 9.636, [8.14, 8.36, 8.57, 8.72, 8.83, 9.03, 9.18, 9.34, 9.52]),
    ('en un solo electrodoméstico.', 'edu', 9.82, 13.439,
     [9.86, 10.09, 10.31, 10.63, 10.80, 11.03, 11.32, 11.59, 11.75, 11.95, 12.28, 12.44, 12.54, 12.64, 12.82, 13.02, 13.21, 13.36]),
    ('Solo necesitas ideas y tiempos correctos,', 'edu', 13.819, 16.271,
     [14.10, 14.20, 14.31, 14.44, 14.56, 14.70, 14.86, 15.02, 15.32, 15.47, 15.63, 15.81, 15.95, 16.16]),
    ('no ser chef.', 'edu', 16.599, 17.164, [16.67, 16.82, 17.07]),
    ('Comer lo mismo cada semana aburre,', 'pain', 18.545, 20.583,
     [18.60, 18.77, 19.14, 19.32, 19.48, 19.65, 19.89, 20.02, 20.17, 20.31, 20.45]),
    ('y terminas abandonando el hábito de cocinar en casa.', 'pain', 20.771, 23.356,
     [20.80, 20.92, 21.07, 21.16, 21.34, 21.52, 21.70, 21.84, 21.98, 22.14, 22.22, 22.38, 22.45, 22.59, 22.86, 22.92, 23.09, 23.27]),
    ('Mi ebook', 'cta', 24.388, 24.857, [24.51, 24.75]),
    ('trae 300 recetas para variar el menú todo el mes.', 'cta', 25.089, 27.953,
     [25.14, 25.27, 25.39, 25.59, 25.75, 25.89, 26.01, 26.15, 26.26, 26.47, 26.52, 26.69, 26.86, 27.22, 27.52, 27.77]),
    ('*Toca *el *Link', 'cta', 28.513, 29.327, [28.55, 28.69, 28.93, 29.09]),
    ('*de *mi *bio', 'cta', 29.572, 30.144, [29.63, 29.79, 30.04]),
    ('*y *empieza *hoy.', 'cta', 30.577, 31.604, [30.70, 30.92, 31.09, 31.36]),
]
SYL = {'airfryer': 3, 'nuggets': 2, 'snacks': 1, 'ebook': 2, 'link': 1, '300': 3, 'y': 1, 'hoy': 1, 'bio': 2,
       'trae': 2, 'menú': 2, 'electrodoméstico': 6}
def syl(w):
    k = w.lower().strip('.,*')
    if k in SYL: return SYL[k]
    return max(1, len(re.findall('[aeiouáéíóúü]+', k)))

WORDS = []; SEGS = []
for txt, sec, a, b, pk in VO:
    ws = txt.split(); ss = [syl(w) for w in ws]; S = sum(ss)
    pk = np.array(pk)
    def st(k): return float(np.interp(k * (len(pk) - 1) / max(1, S - 1), np.arange(len(pk)), pk))
    out = []; k = 0
    for i, (w, s) in enumerate(zip(ws, ss)):
        t0 = st(k) - 0.07 if k > 0 else a
        k += s
        t1 = (st(k) - 0.07) if i + 1 < len(ws) else b
        out.append(dict(w=w.strip('*'), t0=tv(t0), t1=tv(t1), sec=sec, hidden=w.startswith('*')))
    SEGS.append(out); WORDS += out

def WT(word, n=0, end=False):
    c = [w for w in WORDS if w['w'].strip('.,').lower() == word.lower()]
    return c[n]['t1' if end else 't0']

# ---------------------------------------------------------------- captions
KEY = {'nuggets', 'papas', 'electrodoméstico', 'ideas', 'tiempos', 'correctos', 'chef', 'mismo', 'aburre',
       'abandonando', 'casa', 'ebook', '300', 'recetas', 'variar', 'mes', 'solo'}
CHUNKS = []
for s_ in SEGS:
    vis = [w for w in s_ if not w['hidden']]
    cur = []
    for i, w in enumerate(vis):
        cur.append(w)
        nchar = sum(len(x['w']) + 1 for x in cur)
        nxt = vis[i + 1] if i + 1 < len(vis) else None
        brk = w['w'][-1] in '.,' or len(cur) >= 3 or nchar >= 16 or (nxt is not None and nchar + len(nxt['w']) > 19)
        if brk or nxt is None: CHUNKS.append(cur); cur = []
for i, c in enumerate(CHUNKS):
    nxt = CHUNKS[i + 1][0]['t0'] if i + 1 < len(CHUNKS) else 99
    c_end = min(nxt - 0.1, c[-1]['t1'] + 0.45)
    for w in c: w['cend'] = c_end

CAP_SIZE = 76
def draw_captions(F, t):
    for c in CHUNKS:
        st = c[0]['t0']; en = c[0]['cend']
        if not (st - 0.05 <= t < en + 0.15): continue
        sec = c[0]['sec']; dark = sec == 'cta' or (T12 < t < T23)
        base = '#1D1D1F' if dark else '#FFFFFF'
        sp = CAP_SIZE * 0.28
        widths = [text_w(w['w'], FB, CAP_SIZE) for w in c]
        total = sum(widths) + sp * (len(c) - 1)
        x = W / 2 - total / 2
        y = 1410 if sec in ('hook', 'edu') else 1450
        q = p(t, en, 0.14, eo_cubic)
        for w, ww in zip(c, widths):
            pi = p(t, w['t0'] - 0.04, 0.34, eo_quint)
            if pi <= 0: x += ww + sp; continue
            key = w['w'].strip('.,').lower() in KEY
            col = ACC[sec] if key else base
            active = w['t0'] <= t < w['t1'] + 0.05
            bump = math.sin(math.pi * clamp((t - w['t0']) / max(0.2, w['t1'] - w['t0']))) if active else 0
            s = (0.86 + 0.14 * pi) * (1 + 0.045 * bump)
            op = pi * (1 - q); dy = (1 - pi) * 34 - q * 18; bl = (1 - pi) * 7 + q * 5
            cx = x + ww / 2; cy = y + dy
            sh = text_el(w['w'], FB, CAP_SIZE, '#FFFFFF' if dark else '#000000', shadow=10 if dark else 9)
            place(F, sh, cx, cy + (2 if dark else 5), s, op * (0.7 if dark else 0.72), bl)
            place(F, text_el(w['w'], FB, CAP_SIZE, col), cx, cy, s, op, bl)
            x += ww + sp

# ---------------------------------------------------------------- sources
_seg = {}
def probe(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                        '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    a, b = o[2].split('/'); return int(o[0]), int(o[1]), float(a) / float(b)
def seg(path, start, dur):
    k = (path, start, dur)
    if k not in _seg:
        w, h, fps = probe(path)
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-t', str(dur),
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _seg[k] = (np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), fps)
    return _seg[k]

def fit(src, zoom=1.0, px=0.0, py=0.0, interp=cv2.INTER_CUBIC):
    h, w = src.shape[:2]
    s = max(W / w, H / h) * zoom
    M = np.array([[s, 0, W / 2 - s * w / 2 + px], [0, s, H / 2 - s * h / 2 + py]], np.float32)
    out = cv2.warpAffine(src, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
    if out.dtype == np.uint8: out = out.astype(np.float32) / 255
    return out

def clipf(path, start, dur, lt, zoom=1.0, px=0, py=0, rate=1.0):
    arr, fps = seg(path, start, dur)
    x = clamp(lt * rate * fps, 0, len(arr) - 1.001); i = int(x); fr = x - i
    if fr < 0.08 or i + 1 >= len(arr): src = arr[i]
    elif fr > 0.92: src = arr[i + 1]
    else: src = cv2.addWeighted(arr[i], 1 - fr, arr[i + 1], fr, 0)
    return fit(src, zoom, px, py)

def circ_photo(path, box, d):
    im = Image.open(path).convert('RGB').crop(box)
    s = d / min(im.size); im = im.resize((max(d, int(im.width * s + .5)), max(d, int(im.height * s + .5))), Image.LANCZOS)
    ox, oy = (im.width - d) // 2, (im.height - d) // 2; im = im.crop((ox, oy, ox + d, oy + d))
    S = 4; m = Image.new('L', (d * S, d * S), 0); ImageDraw.Draw(m).ellipse((0, 0, d * S - 1, d * S - 1), fill=255)
    m = m.resize((d, d), Image.LANCZOS); im.putalpha(m)
    return to_el(im)

FOOD = {'pimi': (340, 430, 730, 620), 'pollo': (640, 170, 1010, 360), 'croq': (0, 480, 400, 720),
        'nata': (1030, 430, 1365, 610), 'empa': (680, 520, 1080, 740)}

_static = {}
def static(name):
    if name in _static: return _static[name]
    if name == 'dark':
        g = np.clip(1 - ((yy - H * 0.35) / H) ** 2 * 1.2, 0, 1)[..., None]
        v = (np.array(hexc('#050506'), np.float32) * (1 - g) + np.array(hexc('#17171A'), np.float32) * g).astype(np.float32)
    elif name == 'redglow':
        d = ((xx - W / 2) / 620) ** 2 + ((yy - 1150) / 560) ** 2
        v = np.exp(-d * 1.6)[..., None].astype(np.float32)
    elif name == 'light':
        d = ((xx - W / 2) / 900) ** 2 + ((yy - 820) / 1100) ** 2
        g = np.clip(1 - d, 0, 1)[..., None]
        v = (np.array(hexc('#EDEDF0'), np.float32) * (1 - g) + np.array(hexc('#FBFBFD'), np.float32) * g).astype(np.float32)
    elif name == 'warmglow':
        d = ((xx - W * 0.8) / 700) ** 2 + ((yy - 300) / 700) ** 2
        v = (np.exp(-d * 1.3)[..., None] * np.array(hexc('#FFB067'), np.float32)).astype(np.float32)
    elif name == 'grain':
        rng = np.random.default_rng(7)
        v = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] for _ in range(6)]
    elif name == 'cta_bg':
        v = fit(load_img(IMP), 1.0, 0, 0); v = fblur(v, 70); v = grade(v, 1.08, 0.9, 1.05, 0.02, 0.30)
    elif name == 'fryer_card':
        im = load_img(IMQ, (0, 385, 1024, 1000)); cw = 860; ch = int(im.shape[0] * cw / im.shape[1])
        im = cv2.resize(im, (cw, ch), interpolation=cv2.INTER_AREA); im = grade(im, 1.03, 1.05, 1.06, 0.015)
        m = rrect_mask(cw, ch, 56)[..., None]
        v = np.dstack([im * m, m]).astype(np.float32)
    elif name == 'fryer_full':
        im = load_img(IMQ, (0, 385, 1024, 1000)); v = im
    elif name == 'ebook': v = build_ebook()
    elif name.startswith('food_'):
        _, k, d = name.split('_'); v = circ_photo(IMB, FOOD[k], int(d))
    _static[name] = v
    return v

# ---------------------------------------------------------------- icons
def icon2(name, size, color='#FFFFFF', prog=1.0):
    S = 4; n = size * S
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = tuple(int(v * 255) for v in hexc(color)) + (255,)
    lw = max(2, int(n * 0.085))
    if name == 'repeat':
        d.arc((n * .14, n * .14, n * .86, n * .86), 200, 340, fill=c, width=lw)
        d.arc((n * .14, n * .14, n * .86, n * .86), 20, 160, fill=c, width=lw)
        a = n * .13
        d.polygon([(n * .80, n * .22), (n * .80 + a * .2, n * .42), (n * .62, n * .36)], fill=c)
        d.polygon([(n * .20, n * .78), (n * .20 - a * .2, n * .58), (n * .38, n * .64)], fill=c)
    elif name == 'bulb':
        d.ellipse((n * .2, n * .08, n * .8, n * .66), fill=c)
        d.rounded_rectangle((n * .34, n * .56, n * .66, n * .78), radius=n * .05, fill=c)
        d.rounded_rectangle((n * .38, n * .82, n * .62, n * .92), radius=n * .04, fill=c)
    elif name == 'cup':
        d.rounded_rectangle((n * .16, n * .34, n * .7, n * .84), radius=n * .1, fill=c)
        d.arc((n * .58, n * .42, n * .9, n * .72), 270, 90, fill=c, width=lw)
        for x in (.3, .43, .56):
            d.line((n * x, n * .12, n * x, n * .26), fill=c, width=int(lw * .8))
    elif name == 'flame':
        d.polygon([(n * .5, n * .06), (n * .78, n * .42), (n * .82, n * .66), (n * .66, n * .9), (n * .34, n * .9),
                   (n * .18, n * .66), (n * .24, n * .4), (n * .38, n * .5)], fill=c)
    elif name == 'hat':
        for cx_, cy_, r_ in ((.3, .38, .17), (.5, .28, .2), (.7, .38, .17)):
            d.ellipse((n * (cx_ - r_), n * (cy_ - r_), n * (cx_ + r_), n * (cy_ + r_)), fill=c)
        d.rectangle((n * .27, n * .38, n * .73, n * .72), fill=c)
        d.rounded_rectangle((n * .25, n * .76, n * .75, n * .9), radius=n * .03, fill=c)
    elif name == 'gift':
        d.rounded_rectangle((n * .14, n * .42, n * .86, n * .9), radius=n * .06, fill=c)
        d.rounded_rectangle((n * .1, n * .3, n * .9, n * .44), radius=n * .05, fill=c)
        d.ellipse((n * .28, n * .1, n * .5, n * .32), outline=c, width=lw)
        d.ellipse((n * .5, n * .1, n * .72, n * .32), outline=c, width=lw)
    im = im.resize((size, size), Image.LANCZOS)
    return to_el(im)
_i2 = {}
def ic2(*a, **k):
    key = (a, tuple(sorted(k.items())))
    if key not in _i2: _i2[key] = icon2(*a, **k)
    return _i2[key]

def desat(el, k):
    if k <= 0: return el
    l = (el[..., :3] @ LUMA)[..., None]
    out = el.copy(); out[..., :3] = el[..., :3] * (1 - k) + l * k * 0.8
    return out

# ---------------------------------------------------------------- ebook
def build_ebook():
    w, h = 600, 840; S = 2
    im = Image.new('RGBA', (w * S, h * S), (252, 246, 238, 255)); d = ImageDraw.Draw(im)
    cx = w * S / 2
    # foto superior (airfryer con pollo y papas)
    photo = Image.open(IMQ).convert('RGB').crop((300, 360, 1024, 900))
    pw, ph = 600, 370
    sc = max(pw / photo.width, ph / photo.height)
    photo = photo.resize((int(photo.width * sc * S) + 1, int(photo.height * sc * S) + 1), Image.LANCZOS)
    ox = (photo.width - pw * S) // 2; oy = (photo.height - ph * S) // 2
    photo = photo.crop((ox, oy, ox + pw * S, oy + ph * S))
    im.paste(photo, (0, 0))
    # degradado de la foto al papel
    g = Image.new('L', (1, 120 * S)); g.putdata([int(255 * (i / (120 * S - 1)) ** 1.4) for i in range(120 * S)])
    g = g.resize((pw * S, 120 * S)); im.paste(Image.new('RGBA', (pw * S, 120 * S), (252, 246, 238, 255)), (0, (ph - 120) * S), g)
    # sello 300
    d.ellipse((cx - 96 * S, 236 * S, cx + 96 * S, 428 * S), fill=(242, 112, 14, 255))
    d.ellipse((cx - 96 * S, 236 * S, cx + 96 * S, 428 * S), outline=(255, 255, 255, 255), width=6 * S)
    pil_text(d, (cx, 334 * S), '300', FXB, 96 * S, (255, 255, 255, 255), 'mm')
    def fitted(txt, path, size, maxw):
        while font(path, size * S).getlength(txt) > maxw * S: size -= 2
        return size
    s1 = fitted('RECETAS', FXB, 118, 530); pil_text(d, (cx, 512 * S), 'RECETAS', FXB, s1 * S, (29, 29, 31, 255), 'mm')
    pil_text(d, (cx, 590 * S), 'PARA', FB, 44 * S, (29, 29, 31, 255), 'mm')
    s2 = fitted('AIRFRYER', FXB, 104, 520)
    # AIRFRYER con degradado naranja
    tw = int(font(FXB, s2 * S).getlength('AIRFRYER')) + 20; th = int(s2 * S * 1.3)
    m = Image.new('L', (tw, th), 0); ImageDraw.Draw(m).text((tw / 2, th / 2), 'AIRFRYER', font=font(FXB, s2 * S), fill=255, anchor='mm')
    gr = np.linspace(0, 1, th)[:, None]
    col = (np.array([255, 179, 64]) * (1 - gr[..., None]) + np.array([232, 86, 10]) * gr[..., None]) * np.ones((th, tw, 1))
    gim = Image.fromarray(col.astype(np.uint8), 'RGB'); im.paste(gim, (int(cx - tw / 2), int(668 * S - th / 2)), m)
    d.rounded_rectangle((cx - 150 * S, 734 * S, cx + 150 * S, 740 * S), radius=3 * S, fill=(242, 112, 14, 255))
    pil_text(d, (cx, 782 * S), 'Rápidas, saludables y deliciosas', FR, 27 * S, (110, 110, 115, 255), 'mm')
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    xs = np.linspace(0, 1, w, dtype=np.float32)[None, :, None]
    spine = np.clip(1 - xs / 0.05, 0, 1) * 0.22 + np.exp(-((xs - 0.055) / 0.006) ** 2) * -0.10
    a[..., :3] = np.clip(a[..., :3] * (1 - spine), 0, 1)
    gl = np.clip(1 - np.abs((xs + np.linspace(0, 1, h, dtype=np.float32)[:, None, None] * 0.6) - 0.55) / 0.35, 0, 1) * 0.06
    a[..., :3] = np.clip(a[..., :3] + gl, 0, 1)
    a[..., 3] = rrect_mask(w, h, 14)
    a[..., :3] *= a[..., 3:4]
    return a.astype(np.float32)

# ---------------------------------------------------------------- S1 gancho: la airfryer siempre hace lo mismo
DAYS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
T_ROWS = [0.30, 0.66, 1.00, 1.32, 1.62, 1.90, 2.16]
T_LO = None
def row_hist(day):
    k = ('hist', day)
    if k in _static: return _static[k]
    w, h = 820, 84; S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pil_text(d, (8 * S, h * S / 2), day, FTB, 34 * S, (142, 142, 147, 255), 'lm')
    pil_text(d, (250 * S, h * S / 2), 'Nuggets y papas', FB, 38 * S, (29, 29, 31, 255), 'lm')
    el = to_el(im.resize((w, h), Image.LANCZOS)); _static[k] = el
    return el

def S1(t):
    F = clipf(V3, 6.2, 3.8, t, 1.10 + 0.06 * eio_sine(clamp(t / 5)), 0, 60, rate=0.74)
    dk = p(t, WT('te'), 0.6)
    F = grade(F, 0.66 - 0.18 * dk, 1.08, 0.6, 0.0)
    F = vignette(F, 0.75)
    a = spring(t, 0.05, 0.75, 0.8)
    out = p(t, WT('te') - 0.05, 0.6, eio)
    cw, chh = 900, 140 + 7 * 86
    cy0 = TOP + chh / 2 - 20
    s = lerp(0.9, 1, a) * (1 - 0.08 * out)
    cy = cy0 + (1 - a) * -120 - 60 * out
    op = clamp(p(t, 0.05, 0.3)) * (1 - 0.85 * out)
    if op > 0.01:
        glass(F, W / 2, cy, cw * s, chh * s, 48 * s, op, '#F2F2F7', 0.80, 30, 0.5, 0.25)
        top = cy - chh * s / 2
        place(F, ic2('repeat', 46, ORANGE), W / 2 - (cw / 2 - 58) * s, top + 66 * s, s, op, rot=-(t * 120))
        tl = text_el('Historial de tu airfryer', FTB, 34, '#6E6E73')
        place(F, tl, W / 2 - (cw / 2 - 100) * s + tl.shape[1] / 2 * s, top + 66 * s, s, op)
        # contador de repeticiones
        n = sum(1 for tr in T_ROWS if t >= tr)
        if n:
            b = spring(t, T_ROWS[n - 1], 0.45, 0.55)
            pill = text_el(f'×{n}', FB, 38, '#FFFFFF')
            pw = pill.shape[1] + 30
            px_ = W / 2 + (cw / 2 - 50) * s - pw / 2 * s
            place(F, rrect_el(int(pw), 62, 31, '#FF3B30'), px_, top + 66 * s, s * (0.9 + 0.1 * b), op)
            place(F, pill, px_, top + 64 * s, s * (0.9 + 0.1 * b), op)
        for i, (day, tr) in enumerate(zip(DAYS, T_ROWS)):
            r = spring(t, tr, 0.5, 0.7)
            if r <= 0: continue
            ry = top + (140 + i * 86 + 20) * s + (1 - r) * 30
            o = op * clamp(p(t, tr, 0.18))
            if i: place(F, rrect_el(int(cw - 80), 2, 1, '#D1D1D6'), W / 2, ry - 43 * s, s, o * 0.8)
            place(F, row_hist(day), W / 2 + 10 * s, ry, s * lerp(0.94, 1, r), o, (1 - clamp(r)) * 5)
            place(F, food_icon('croq', 60), W / 2 + (cw / 2 - 70) * s, ry, s * lerp(0.6, 1, r), o)
    # "lo mejor."
    tl = WT('lo')
    if t > tl - 0.05:
        sp_ = spring(t, tl - 0.02, 0.55, 0.7)
        el = text_el('lo mejor.', FXB, 196, grad=('#FFC247', '#FF6A1A'))
        place(F, text_el('lo mejor.', FXB, 196, '#000000', shadow=24), W / 2, 980, lerp(1.35, 1, sp_), 0.55 * clamp(sp_ * 1.5))
        place(F, el, W / 2, 965, lerp(1.35, 1, sp_), clamp(p(t, tl, 0.2)), (1 - clamp(sp_)) * 18)
    return F

def food_icon(k, d): return static(f'food_{k}_{d}')

# ---------------------------------------------------------------- S2 educacion: 5 comidas, 1 electrodomestico
MEALS = [('Desayuno', 'Tostadas francesas', '6 min', None, 'desayuno'),
         ('Almuerzo', 'Pimientos rellenos', '15 min', 'pimi', 'almuerzo'),
         ('Cena', 'Pollo con papas', '20 min', 'pollo', 'cena'),
         ('Snacks', 'Croquetas crujientes', '10 min', 'croq', 'snacks'),
         ('Postres', 'Pastelitos de nata', '12 min', 'nata', 'postres')]
RW, RH, RSP = 860, 150, 166
ROW0 = 640
def meal_row(title, sub, mins, img):
    k = ('meal', title)
    if k in _static: return _static[k]
    w, h = RW, RH; S = 2
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=40 * S, fill=(255, 255, 255, 255))
    if img:
        ph = static(f'food_{img}_{108 * S}')
        pi_ = Image.fromarray((np.dstack([ph[..., :3] / np.maximum(ph[..., 3:4], 1e-4), ph[..., 3:4]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA')
        im.alpha_composite(pi_, (22 * S, 21 * S))
    else:
        g = np.linspace(0, 1, 108 * S)[:, None, None] * np.ones((1, 108 * S, 1))
        col = np.array([255, 196, 80]) * (1 - g) + np.array([255, 128, 30]) * g
        m = Image.new('L', (108 * S, 108 * S), 0); ImageDraw.Draw(m).ellipse((0, 0, 108 * S - 1, 108 * S - 1), fill=255)
        im.paste(Image.fromarray(col.astype(np.uint8), 'RGB'), (22 * S, 21 * S), m)
        cup = icon2('cup', 56 * S, '#FFFFFF')
        ci = Image.fromarray((np.dstack([cup[..., :3] / np.maximum(cup[..., 3:4], 1e-4), cup[..., 3:4]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA')
        im.alpha_composite(ci, (48 * S, 46 * S))
    pil_text(d, (156 * S, 52 * S), title, FB, 50 * S, (29, 29, 31, 255), 'lm')
    pil_text(d, (156 * S, 102 * S), sub, FR, 32 * S, (110, 110, 115, 255), 'lm')
    # chip de tiempo
    tw = font(FTB, 30 * S).getlength(mins)
    x1 = (w - 30) * S; x0 = x1 - tw - 36 * S
    d.rounded_rectangle((x0, 54 * S, x1, 98 * S), radius=22 * S, fill=(255, 241, 226, 255))
    pil_text(d, ((x0 + x1) / 2, 76 * S), mins, FTB, 30 * S, (232, 100, 10, 255), 'mm')
    el = to_el(im.resize((w, h), Image.LANCZOS)); _static[k] = el
    return el

def S2(t):
    F = static('light').copy()
    drift = 1 + 0.02 * eio_sine(clamp((t - 5) / 7))
    t_c = WT('en')                       # "en un solo electrodomestico"
    col = p(t, t_c - 0.1, 0.55, eio)
    # titular
    ts = WT('se')
    pi = p(t, ts - 0.1, 0.7, eo_expo)
    if pi > 0:
        el = text_el('Se puede preparar', FB, 92, '#1D1D1F')
        place(F, el, W / 2, TOP + 80 + (1 - pi) * 50 - 60 * col, 0.94 + 0.06 * pi, clamp(pi * 1.3) * (1 - col), (1 - pi) * 16 + col * 10)
    for i, (title, sub, mins, img, wd) in enumerate(MEALS):
        tr = WT(wd) - 0.08
        r = spring(t, tr, 0.6, 0.72)
        if r <= 0: continue
        y = ROW0 + i * RSP
        ci = p(t, t_c - 0.1 + i * 0.05, 0.5, eio)
        cy = lerp(y + (1 - r) * 90, 900, ci) * 1
        s = lerp(0.9, 1, r) * lerp(1, 0.55, ci) * drift
        o = clamp(p(t, tr, 0.2)) * (1 - ci)
        if o < 0.01: continue
        place(F, shadow_el(RW, RH, 40, 26), W / 2, cy + 14, s, 0.14 * o)
        place(F, meal_row(title, sub, mins, img), W / 2, cy, s, o, (1 - clamp(r)) * 6 + ci * 8)
    # tarjeta airfryer
    a = spring(t, t_c + 0.15, 0.8, 0.8)
    if a > 0:
        card = static('fryer_card')
        s = lerp(0.7, 1, a) + 0.03 * clamp((t - t_c) / 3)
        place(F, shadow_el(card.shape[1], card.shape[0], 56, 40), W / 2, 900 + 30, s, 0.3 * clamp(a))
        place(F, card, W / 2, 900, s, clamp(a * 1.5), (1 - clamp(a)) * 10)
        # pildora
        b = spring(t, t_c + 0.7, 0.6, 0.7)
        if b > 0:
            lab = text_el('1 airfryer · 5 comidas', FTB, 40, '#1D1D1F')
            pw = lab.shape[1] + 56 + 70; ph = 104
            cy = 900 + card.shape[0] / 2 * s - 10 + (1 - b) * 30
            so = lerp(0.7, 1, b); o = clamp(b * 1.5)
            glass(F, W / 2, cy, pw * so, ph * so, 52 * so, o, '#FFFFFF', 0.82, 26, 0.7, 0.25)
            left = W / 2 - pw * so / 2 + 34 * so
            place(F, ic2('flame', 44, ORANGE), left + 22 * so, cy, so, o)
            place(F, lab, left + (44 + 18) * so + lab.shape[1] / 2 * so, cy, so, o)
    return F

def fryer_rect(t):
    """rect de la foto de la airfryer en S2 (para la transicion de tarjeta)."""
    card = static('fryer_card'); t_c = WT('en')
    s = 1 + 0.03 * clamp((t - t_c) / 3)
    return card.shape[1] * s, card.shape[0] * s, 900

# ---------------------------------------------------------------- S3 ideas + tiempos + sin ser chef
T_S3 = 12.45
T_TIME = None
def S3_bg(t):
    t1 = WT('tiempos') - 0.25; t2 = WT('no') - 0.2
    def a(t):
        F = clipf(V2, 0.3, 2.6, t - T_S3, 1.12 - 0.05 * clamp((t - T_S3) / 2), 0, 0)
        return grade(F, 1.03, 1.08, 1.06, 0.03)
    def b(t):
        F = clipf(V2, 8.4, 2.6, t - t1, 1.04 + 0.05 * clamp((t - t1) / 1.6), 0, 0)
        return grade(F, 1.03, 1.08, 1.08, 0.03)
    def c(t):
        F = clipf(V1, 6.0, 2.1, t - t2, 1.08 + 0.05 * clamp((t - t2) / 1.6), -40, 0)
        return grade(F, 1.04, 1.06, 1.04, 0.03)
    if t < t1: F = a(t)
    elif t < t1 + 0.3:
        x = eio((t - t1) / 0.3)
        F = scale_frame(a(t), 1 + 0.1 * x, 16 * x) * (1 - x) + scale_frame(b(t), 1.08 - 0.08 * x, 16 * (1 - x)) * x
    elif t < t2: F = b(t)
    elif t < t2 + 0.3:
        x = eio((t - t2) / 0.3)
        F = scale_frame(b(t), 1 + 0.1 * x, 16 * x) * (1 - x) + scale_frame(c(t), 1.08 - 0.08 * x, 16 * (1 - x)) * x
    else: F = c(t)
    return vignette(F, 0.35)

def S3(t):
    F = S3_bg(t)
    ti = WT('ideas') - 0.15; tt = WT('tiempos') - 0.1; tn = WT('no') - 0.05
    a = spring(t, ti, 0.7, 0.78)
    mph = p(t, tt, 0.5, eio)
    ex = p(t, tn - 0.1, 0.3, eio)
    if a > 0:
        cw, ch = 880, 200
        s = lerp(0.88, 1, a) * (1 - 0.05 * ex)
        cy = TOP + 40 + (1 - a) * -80 - 30 * ex
        op = clamp(p(t, ti, 0.25)) * (1 - ex)
        if op > 0.01:
            glass(F, W / 2, cy, cw * s, ch * s, 54 * s, op, '#FFFFFF', 0.76, 28, 0.6, 0.22)
            ix = W / 2 - (cw / 2 - 100) * s
            o1, o2 = op * (1 - mph), op * mph
            if o1 > 0.01:
                glow = 0.5 + 0.5 * math.sin((t - ti) * 6)
                place(F, circle_el(120, '#FFF1C2'), ix, cy, s * (1 + 0.04 * glow), o1)
                place(F, ic2('bulb', 64, '#FFB800'), ix, cy - 2 * s, s, o1)
                t1_ = text_el('Idea de hoy', FTB, 32, '#6E6E73'); t2_ = text_el('Carne con papas', FB, 56, '#1D1D1F')
                lx = ix + 90 * s
                place(F, t1_, lx + t1_.shape[1] / 2 * s, cy - 34 * s, s, o1, mph * 8)
                place(F, t2_, lx + t2_.shape[1] / 2 * s, cy + 22 * s, s, o1, mph * 8)
            if o2 > 0.01:
                pr = 1 - 0.85 * p(t, tt, 1.6, eo_cubic)
                place(F, icon('ring', 140, ORANGE, prog=pr), ix, cy, s, o2)
                place(F, ic2('flame', 52, ORANGE), ix, cy, s, o2)
                t1_ = text_el('200 °C', FB, 56, '#1D1D1F')
                secs = int(15 * 60 * pr)
                t2_ = text_el(f'{secs // 60:02d}:{secs % 60:02d} · punto perfecto', FTB, 32, '#6E6E73')
                lx = ix + 90 * s
                place(F, t1_, lx + t1_.shape[1] / 2 * s, cy - 26 * s, s, o2, (1 - mph) * 8)
                place(F, t2_, lx + t2_.shape[1] / 2 * s, cy + 32 * s, s, o2, (1 - mph) * 8)
    # pildora "Sin ser chef"
    b = spring(t, tn + 0.05, 0.65, 0.75)
    if b > 0:
        lab = text_el('Sin ser chef', FB, 46, '#1D1D1F')
        pw = lab.shape[1] + 70 + 76; ph = 116
        s = lerp(0.8, 1, b); cy = TOP + 40 + (1 - b) * -60
        o = clamp(p(t, tn + 0.05, 0.25))
        glass(F, W / 2, cy, pw * s, ph * s, 58 * s, o, '#FFFFFF', 0.8, 26, 0.6, 0.22)
        left = W / 2 - pw * s / 2 + 30 * s
        place(F, circle_el(62, '#30D158'), left + 31 * s, cy, s * clamp(spring(t, tn + 0.2, 0.45, 0.6)), o)
        place(F, icon('check', 44, '#FFFFFF', prog=p(t, tn + 0.3, 0.3)), left + 31 * s, cy, s, o)
        place(F, lab, left + (62 + 20) * s + lab.shape[1] / 2 * s, cy - 2 * s, s, o)
    return F

# ---------------------------------------------------------------- S4 dolor: lo mismo cada semana
def S4(t):
    F = static('dark').copy()
    tb = WT('aburre'); tt = WT('terminas'); ta = WT('abandonando'); tc = WT('casa', end=True)
    t_br = tc + 0.15
    glow = 0.10 + 0.08 * p(t, 17.3, 2.5) + 0.14 * p(t, ta, 1.2) - 0.32 * p(t, t_br, 0.5)
    F += static('redglow') * (np.array(hexc('#FF2D20'), np.float32) * max(0, glow))
    F += static('grain')[int(t * FPS) % 6] * 0.018
    np.clip(F, 0, 1, out=F)
    up = p(t, tt - 0.1, 0.6, eio)
    out = p(t, t_br - 0.1, 0.5, eio)
    gray = p(t, tb - 0.05, 0.4)
    shake = math.sin((t - tb) * 38) * 7 * math.exp(-(t - tb) * 4) if t > tb else 0
    # tarjeta de 4 semanas
    wk_t = [WT('comer') - 0.05, WT('mismo') - 0.05, WT('cada') - 0.05, WT('semana') - 0.05]
    cw, chh = 920, 110 + 4 * 112
    s0 = lerp(1, 0.78, up)
    cy = lerp(TOP + chh / 2 + 10, TOP + chh * 0.78 / 2 - 20, up)
    a = spring(t, wk_t[0] - 0.15, 0.7, 0.8)
    op = clamp(p(t, wk_t[0] - 0.15, 0.3)) * (1 - 0.45 * up) * (1 - out)
    if op > 0.01:
        s = s0 * lerp(0.92, 1, a)
        cxx = W / 2 + shake
        glass(F, cxx, cy, cw * s, chh * s, 44 * s, op, '#FFFFFF', 0.07, 24, 0.16, 0.0)
        top = cy - chh * s / 2
        tl = text_el('Tu menú', FTB, 34, '#8E8E93')
        place(F, tl, cxx - (cw / 2 - 44) * s + tl.shape[1] / 2 * s, top + 56 * s, s, op)
        if gray > 0:
            rl = text_el('Repetido ×28', FB, 36, '#FF453A')
            place(F, rl, cxx + (cw / 2 - 44) * s - rl.shape[1] / 2 * s - (1 - gray) * 20, top + 56 * s, s, op * gray)
        for wi, tw_ in enumerate(wk_t):
            r = spring(t, tw_, 0.55, 0.72)
            if r <= 0: continue
            ry = top + (110 + wi * 112 + 50) * s + (1 - r) * 40
            o = op * clamp(p(t, tw_, 0.2))
            lab = text_el(f'Sem {wi + 1}', FTB, 30, '#8E8E93')
            place(F, lab, cxx - (cw / 2 - 44) * s + lab.shape[1] / 2 * s, ry, s, o)
            for d in range(7):
                rr = spring(t, tw_ + d * 0.035, 0.45, 0.6)
                if rr <= 0: continue
                dx = (-200 + d * 100) * s
                el = desat(food_icon('croq', 80), gray * 0.9)
                place(F, el, cxx + dx, ry, s * rr, o * (1 - 0.35 * gray))
    # racha que se pierde
    if t > tt - 0.2 and out < 1:
        b = spring(t, tt - 0.1, 0.7, 0.8)
        o = clamp(p(t, tt - 0.1, 0.3)) * (1 - out)
        cyr = 1110 + (1 - b) * 80
        dr = p(t, ta, tc - ta, eio)
        n = int(round(12 * (1 - dr)))
        place(F, icon('ring', 330, '#FF453A', prog=max(0.001, 1 - dr)), W / 2, cyr, lerp(0.85, 1, b), o)
        num = text_el(str(n), FXB, 150, '#FFFFFF' if n else '#FF453A')
        pulse = 1 + 0.06 * math.sin(math.pi * clamp((t - (ta + (tc - ta))) / 0.4)) if t > tc else 1
        place(F, num, W / 2, cyr - 8, lerp(0.85, 1, b) * pulse, o)
        lab = text_el('días seguidos cocinando en casa', FM, 36, '#8E8E93')
        place(F, lab, W / 2, cyr + 210, 1, o * p(t, tt + 0.1, 0.4))
    if t > t_br:
        a = p(t, t_br + 0.05, 0.8, eo_expo)
        el = text_el('Necesitas más ideas.', FSB, 80, '#FFFFFF')
        place(F, el, W / 2, 940 + (1 - a) * 40, 0.95 + 0.05 * a, a, (1 - a) * 14)
    return F

# ---------------------------------------------------------------- S5 CTA
T5 = 23.55
CAT = ['#FF9F0A', '#30D158', '#FF453A', '#0A84FF', '#BF5AF2']
def month(F, t, cx, cy, t_in, t_fill, t_out):
    a = spring(t, t_in, 0.7, 0.78)
    if a <= 0: return
    ex = p(t, t_out, 0.3, eio)
    s = lerp(0.88, 1, a) * (1 - 0.05 * ex); op = clamp(p(t, t_in, 0.25)) * (1 - ex)
    cyy = cy + (1 - a) * 80 - 30 * ex
    if op <= 0.01: return
    cw, chh = 900, 330
    glass(F, cx, cyy, cw * s, chh * s, 50 * s, op, '#FFFFFF', 0.78, 28, 0.6, 0.22)
    top = cyy - chh * s / 2
    tl = text_el('Tu menú del mes', FTB, 32, '#6E6E73')
    place(F, tl, cx + (-cw / 2 + 44 + tl.shape[1] / 2) * s, top + 52 * s, s, op)
    dn = p(t, t_fill + 30 * 0.035 + 0.05, 0.4)
    if dn > 0:
        dl = text_el('30 días distintos', FB, 32, '#1E9E45')
        place(F, dl, cx + (cw / 2 - 44 - dl.shape[1] / 2) * s - (1 - dn) * 20, top + 52 * s, s, op * dn, (1 - dn) * 6)
    for i in range(30):
        r_, c_ = divmod(i, 10)
        x = cx + (-cw / 2 + 80 + c_ * 82) * s
        y = top + (122 + r_ * 76) * s
        f = spring(t, t_fill + i * 0.035, 0.4, 0.6)
        place(F, ring_outline(56, '#D1D1D6', 3), x, y, s, op * (1 - clamp(f)))
        if f > 0: place(F, circle_el(56, CAT[(i * 7) % 5]), x, y, s * f, op)

def S5(t):
    lt = t - T5
    F = fit(static('cta_bg'), 1.12 - 0.06 * clamp(lt / 9), 0, 0, cv2.INTER_LINEAR)
    F += static('warmglow') * 0.12 * (0.6 + 0.4 * math.sin(lt * 1.3))
    book = static('ebook')
    tb = WT('mi') - 0.25
    t300 = WT('300') - 0.1; tmen = WT('menú') - 0.2; tlink = WT('toca') - 0.1
    a = spring(t, tb, 0.95, 0.78)
    mv = p(t, tmen - 0.1, 0.8, eio)
    fy = math.sin((t - tb) * 1.6) * 8
    cy = lerp(1350, 880, a) + fy + lerp(0, -230, mv)
    s = lerp(0.8, 0.98, clamp(a)) * lerp(1.0, 0.74, mv)
    ry = lerp(-38, -14, a) + 5 * math.sin((t - tb) * 0.9) + 6 * mv
    rx = 3 * math.sin((t - tb) * 0.7)
    op = clamp(p(t, tb, 0.35))
    if op > 0:
        place(F, shadow_el(600, 840, 14, 50), W / 2 + 30 * s, cy + 50 * s, s * 1.02, 0.45 * op)
        place_persp(F, book, W / 2, cy, s, ry, rx, op, (1 - clamp(a)) * 10)
    ex = p(t, tmen - 0.2, 0.35, eio)
    c1 = spring(t, t300, 0.6, 0.7)
    if c1 > 0 and ex < 1:
        n = int(round(300 * p(t, t300 + 0.05, 1.1, eo_cubic)))
        lab = text_el(f'+{n} recetas', FB, 42, '#1D1D1F')
        lw_ = text_w('+300 recetas', FB, 42)
        cw, ch = lw_ + 70, 104
        cx, cyy = 790, 500 + (1 - c1) * 40
        so = lerp(0.6, 1, c1) * (1 - 0.1 * ex); o = clamp(c1 * 1.5) * (1 - ex)
        glass(F, cx, cyy, cw * so, ch * so, 52 * so, o, '#FFFFFF', 0.82, 26, 0.7, 0.25)
        place(F, lab, cx - (lw_ / 2 - lab.shape[1] / 2 + 6) * so, cyy, so, o, (1 - clamp(c1)) * 6)
    t5b = WT('recetas', 0) + 0.25
    c2 = spring(t, t5b, 0.6, 0.7)
    if c2 > 0 and ex < 1:
        lab = text_el('+5 bonos de regalo', FTB, 38, '#1D1D1F')
        cw, ch = lab.shape[1] + 56 + 60, 100
        cx, cyy = 340, 1290 + (1 - c2) * 40
        so = lerp(0.6, 1, c2) * (1 - 0.1 * ex); o = clamp(c2 * 1.5) * (1 - ex)
        glass(F, cx, cyy, cw * so, ch * so, 50 * so, o, '#FFFFFF', 0.82, 26, 0.7, 0.25)
        left = cx - cw * so / 2 + 30 * so
        place(F, ic2('gift', 44, ORANGE), left + 22 * so, cyy - 2 * so, so, o, rot=6 * math.sin((t - t5b) * 5) * math.exp(-(t - t5b)))
        place(F, lab, left + 60 * so + lab.shape[1] / 2 * so, cyy, so, o)
    month(F, t, W / 2, 1190, tmen, tmen + 0.25, tlink - 0.35)
    # boton
    b = spring(t, tlink, 0.65, 0.68)
    if b > 0:
        tp = WT('link') + 0.05
        press = math.sin(math.pi * clamp((t - tp) / 0.3)) if t > tp else 0
        s = lerp(0.7, 1, b) * (1 - 0.045 * press)
        o = clamp(p(t, tlink, 0.25))
        bw, bh = 700, 156
        cy = 1250 + (1 - b) * 60
        place(F, shadow_el(bw, bh, 78, 30), W / 2, cy + 26, s, 0.35 * o)
        g = np.zeros((bh, bw, 4), np.float32)
        ys_ = np.linspace(0, 1, bh, dtype=np.float32)[:, None, None]
        g[..., :3] = np.array(hexc('#FF9A2E'), np.float32) * (1 - ys_) + np.array(hexc('#E8560A'), np.float32) * ys_
        m = rrect_mask(bw, bh, 78); g[..., 3] = m; g[..., :3] *= m[..., None]
        place(F, g, W / 2, cy, s, o)
        sh = p(t, tlink + 0.6, 0.75, eio)
        sh2 = p(t, tlink + 2.2, 0.75, eio)
        for v_ in (sh, sh2):
            if 0 < v_ < 1:
                band = np.zeros((bh, bw, 4), np.float32)
                xs = np.arange(bw, dtype=np.float32)[None, :] + np.arange(bh, dtype=np.float32)[:, None] * 0.5
                c = lerp(-200, bw + 200, v_)
                v = np.exp(-((xs - c) / 70) ** 2) * 0.28 * m
                band[..., :3] = v[..., None]; band[..., 3] = v
                place(F, band, W / 2, cy, s, o)
        lab = text_el('Link en mi bio', FB, 56, '#FFFFFF')
        tot = lab.shape[1] + 20 + 50
        lx = W / 2 - tot / 2 * s
        place(F, lab, lx + lab.shape[1] / 2 * s, cy - 2 * s, s, o)
        ar = icon_c('arrow', 50, '#FFFFFF')
        nud = 6 * math.sin((t - tlink) * 5) if t > tlink + 0.4 else 0
        place(F, ar, lx + (lab.shape[1] + 20 + 25) * s + nud * 0.7, cy - nud * 0.7, s, o)
        if t > tp:
            r = p(t, tp, 0.6, eo_cubic)
            place(F, ring_outline(200, '#FFFFFF', 6), W / 2 + 120, cy + 10, 0.2 + 1.2 * r, (1 - r) * 0.8)
            place(F, circle_el(90, '#FFFFFF'), W / 2 + 120, cy + 10, 0.6 + 0.3 * r, (1 - r) * 0.35)
        te = WT('empieza') - 0.1
        q = p(t, te, 0.5)
        tl = text_el('Empieza hoy · descarga inmediata', FSB, 36, '#3A3A3C')
        place(F, tl, W / 2, cy + 136, 1, o * q, (1 - q) * 6)
    return F

# ---------------------------------------------------------------- timeline
T12 = 4.95; T23 = 12.40; T34 = 16.75; T45 = T5
def frame(t):
    if t < T12: F = S1(t)
    elif t < T12 + 0.45:
        x = eio((t - T12) / 0.45)
        A = scale_frame(S1(t), 1 + 0.14 * x, 26 * x)
        B = scale_frame(S2(t), 0.96 + 0.04 * x)
        F = A * (1 - x) + B * x
    elif t < T23: F = S2(t)
    elif t < T23 + 0.65:
        # la foto de la airfryer se abre y se convierte en el video
        x = p(t, T23, 0.65, eo_expo)
        A = S2(t)
        cw0, ch0, cy0 = fryer_rect(t)
        B = S3(t)
        cw, ch = int(round(lerp(cw0, W, x))), int(round(lerp(ch0, H, x)))
        cyy = lerp(cy0, H / 2, x)
        r = lerp(56, 0, x)
        F = A
        m = rrect_mask(cw, ch, r)
        x0 = int(round(W / 2 - cw / 2)); y0 = int(round(cyy - ch / 2))
        y0c = max(0, y0); y1c = min(H, y0 + ch)
        mm = m[y0c - y0:y1c - y0][..., None] * clamp((t - T23) / 0.15)
        F[y0c:y1c, x0:x0 + cw] = F[y0c:y1c, x0:x0 + cw] * (1 - mm) + B[y0c:y1c, x0:x0 + cw] * mm
    elif t < T34: F = S3(t)
    elif t < T34 + 0.5:
        x = eio((t - T34) / 0.5)
        A = scale_frame(S3(t), 1 + 0.1 * x, 26 * x) * (1 - 0.8 * x)
        F = A * (1 - x) + S4(t) * x
    elif t < T45: F = S4(t)
    elif t < T45 + 0.5:
        x = eio((t - T45) / 0.5)
        A = scale_frame(S4(t), 1 + 0.06 * x, 20 * x)
        B = scale_frame(S5(t), 1.06 - 0.06 * x, 20 * (1 - x))
        F = A * (1 - x) + B * x + math.sin(math.pi * x) * 0.25
    else: F = S5(t)
    F = np.ascontiguousarray(F, dtype=np.float32)
    if t > DUR - 0.6: F *= 1 - 0.0 * p(t, DUR - 0.6, 0.6)
    draw_captions(F, t)
    return np.clip(F, 0, 1)

def to8(F): return (F * 255 + 0.5).astype(np.uint8)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'words':
        for w in WORDS: print(f"{w['t0']:6.2f} {w['t1']:6.2f} {'H' if w['hidden'] else ' '} {w['w']}")
        json.dump([dict(w=w['w'], t0=w['t0'], t1=w['t1']) for w in WORDS], open('words.json', 'w'), ensure_ascii=False)
    elif mode == 'stills':
        SD = os.environ.get('SD', 'stills'); os.makedirs(SD, exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts)
            Image.fromarray(to8(frame(t))).save(f'{SD}/t{t:05.2f}.jpg', quality=88)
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
