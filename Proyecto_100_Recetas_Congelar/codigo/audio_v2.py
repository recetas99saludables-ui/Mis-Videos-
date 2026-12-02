import numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
import json
SR = 44100; DUR = 32.8
_d = json.load(open('anchors_v2.json')); _an = np.array(_d['an']); _ao = np.array(_d['ao'])
def T(to): return float(np.interp(to, _ao, _an))
N = int(SR * DUR)
rng = np.random.default_rng(3)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))

def nf(name):
    names = {'C': 0, 'C#': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
    n, o = name[:-1], int(name[-1]); return 440 * 2 ** ((names[n] + 12 * (o + 1) - 69) / 12)

def add(buf, x, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(x))
    if j <= i: return
    x = x[:j - i] * g
    buf[i:j, 0] += x * (1 - pan) ** .5 * .9; buf[i:j, 1] += x * (1 + pan) ** .5 * .9

def lp(x, fc, order=2): return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, order=2): return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)

def pad(freqs, dur, att=0.6, rel=0.8, bright=6, fc=1800):
    n = int((dur + rel) * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0.0, 0.004):
            ph = rng.uniform(0, 6.28)
            for h in range(1, bright + 1):
                out += np.sin(2 * np.pi * f * (1 + det) * h * tt + ph * h) / h ** 1.6
    env = np.minimum(1, tt / att) * np.where(tt > dur, np.exp(-(tt - dur) / (rel / 3)), 1)
    return lp(out * env, fc) / (len(freqs) * 3)

def pluck(f, dur=0.6, bright=0.4):
    tt = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f * tt) + bright * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt / 0.18)
    return x * np.minimum(1, tt / 0.003)

def kick(g=1.0):
    tt = np.arange(int(0.35 * SR)) / SR
    f = 45 + 80 * np.exp(-tt / 0.04)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.12) * g

def hat():
    x = hp(rng.normal(0, 1, int(0.05 * SR)), 7000); return x * np.exp(-np.arange(len(x)) / SR / 0.012)

def blip(f, d=0.09, dec=0.05):
    tt = np.arange(int(d * SR)) / SR
    return np.sin(2 * np.pi * f * tt) * np.exp(-tt / dec) * np.minimum(1, tt / 0.002)

def whoosh(d=0.6, lo=300, hi=5000, peak=0.6):
    n = int(d * SR); x = rng.normal(0, 1, n); out = np.zeros(n)
    blk = 512
    for i in range(0, n, blk):
        q = i / n; fc = lo * (hi / lo) ** (np.sin(np.pi * min(1, q / peak * 0.5)) if q < peak else 1 - (q - peak) / (1 - peak) * 0.6)
        seg = x[max(0, i - 2048):i + blk]
        out[i:i + blk] = bp(seg, max(60, fc * 0.5), min(SR / 2 - 100, fc * 1.6))[-len(out[i:i + blk]):]
    tt = np.arange(n) / n
    env = np.where(tt < peak, (tt / peak) ** 2, np.exp(-(tt - peak) / 0.12))
    return out * env

# ---- MUSIC (sections in new timeline)
E0, P0, C0, END = T(3.0), T(15.0), T(23.0), DUR
add(mus, pad([nf('A1'), nf('E2'), nf('A2')], E0, 0.3, 0.6, 4, 600), 0.0, 0, 0.9)
k = 0
while 0.3 + k * 0.6 < E0 - 0.5:
    add(mus, blip(nf('E5'), 0.25, 0.08), 0.3 + k * 0.6, (-0.3, 0.3)[k % 2], 0.06); k += 1
riser = hp(rng.normal(0, 1, int(0.9 * SR)), 2000) * np.linspace(0, 1, int(0.9 * SR)) ** 3
add(mus, riser, E0 - 1.0, 0, 0.05)
beat = 60 / 96
cd = (P0 - E0) / 4
edu = [['C3', 'E3', 'G3', 'B3'], ['A2', 'C3', 'E3', 'G3'], ['F2', 'A2', 'C3', 'E3'], ['G2', 'B2', 'D3', 'E3']]
for ci, notes in enumerate(edu):
    st = E0 + ci * cd
    fr = [nf(n) for n in notes]
    add(mus, pad(fr, cd, 0.5, 0.7, 6, 2200), st, 0, 0.75)
    add(mus, pad([fr[0] / 2], cd, 0.2, 0.4, 3, 300), st, 0, 0.9)
    arp = [fr[0] * 2, fr[2] * 2, fr[3] * 2, fr[1] * 4, fr[3] * 2, fr[2] * 2]
for k in range(int((P0 - E0) / (beat / 2))):
    t = E0 + k * beat / 2
    ci = min(3, int((t - E0) / cd)); fr = [nf(n) for n in edu[ci]]
    arp = [fr[0] * 2, fr[2] * 2, fr[3] * 2, fr[1] * 4, fr[3] * 2, fr[2] * 2]
    add(mus, pluck(arp[k % len(arp)]), t, (-0.35, 0.35)[k % 2], 0.10)
    add(mus, pluck(arp[k % len(arp)]) * 0.35, t + beat * 0.75, (0.5, -0.5)[k % 2], 0.10)
t = T(6.4)
while t < P0 - 0.2:
    add(mus, kick(0.5), t); add(mus, hat(), t + beat / 2, 0.2, 0.18); t += beat
sw = T(21.2)
add(mus, pad([nf('A1'), nf('E2'), nf('A2'), nf('C3')], sw - P0 + 0.2, 1.0, 1.2, 4, 700), P0, 0, 0.9)
t = P0 + 0.6
while t < sw - 0.4:
    add(mus, kick(0.55), t); add(mus, kick(0.35), t + 0.22); t += 1.25
add(mus, pad([nf('C3'), nf('E3'), nf('G3')], C0 - sw, 1.0, 0.8, 5, 1600), sw, 0, 0.6)
add(mus, hp(rng.normal(0, 1, int(0.8 * SR)), 3000) * np.linspace(0, 1, int(0.8 * SR)) ** 3, C0 - 0.85, 0, 0.05)
L = END - C0
cta = [(['F2', 'A2', 'C3', 'E3'], 0, .25), (['G2', 'B2', 'D3', 'G3'], .25, .25), (['A2', 'C3', 'E3', 'G3'], .5, .2), (['C3', 'E3', 'G3', 'D4'], .7, .3)]
for notes, a_, d_ in cta:
    st, d = C0 + a_ * L, d_ * L
    fr = [nf(n) for n in notes]
    add(mus, pad(fr, d, 0.25, 1.2, 7, 2800), st, 0, 0.8)
    add(mus, pad([fr[0] / 2], d, 0.1, 0.6, 3, 300), st, 0, 0.9)
    arp = [fr[0] * 4, fr[2] * 2, fr[3] * 2, fr[1] * 4]
    for k in range(int(d / (beat / 2))):
        tt_ = st + k * beat / 2
        if tt_ > END - 0.8: break
        add(mus, pluck(arp[k % 4], 0.6, 0.6), tt_, (-0.4, 0.4)[k % 2], 0.11)
t = C0
while t < END - 1.0:
    add(mus, kick(0.5), t); add(mus, hat(), t + beat / 2, 0.2, 0.22); t += beat

# ---- SFX (v2: efectos de la biblioteca recursos/sfx donde suman realismo)
import os
from scipy.signal import resample_poly
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'recursos', 'sfx')
def lib(name):
    r, x = wf.read(os.path.join(LIB, name + '.wav'))
    x = x.astype(np.float64) / 32768 if x.dtype == np.int16 else x.astype(np.float64)
    if x.ndim > 1: x = x.mean(1)
    return resample_poly(x, SR, r) if r != SR else x
WH = lib('whoosh'); WG = lib('whoosh_grave')
for k, tt_ in enumerate((2.85, 6.15, 9.85, 11.95, 14.85, 22.75)):
    w_ = WG if tt_ in (2.85, 14.85) else WH
    add(sfx, w_, T(tt_) - 0.22, (-0.2, 0.2)[k % 2], 0.30)
NOTI = lib('notificacion')
for tt_ in (0.30, 0.95, 1.55):
    add(sfx, NOTI, T(tt_), 0.1, 0.22)
bt = np.arange(int(0.8 * SR)) / SR
boom = np.sin(2 * np.pi * (50 + 40 * np.exp(-bt / 0.05)) * bt) * np.exp(-bt / 0.25)
add(sfx, lib('impacto'), T(2.22), 0, 0.45); add(sfx, boom, T(2.22), 0, 0.5); add(sfx, lp(rng.normal(0, 1, int(0.4 * SR)), 900) * np.exp(-np.arange(int(0.4 * SR)) / SR / 0.08), T(2.22), 0, 0.3)
for k, s in enumerate([3.1, 3.9, 4.75, 5.3]): add(sfx, blip(880 * (1.12 ** k), 0.1, 0.04), T(s), 0, 0.12)
add(sfx, whoosh(0.35, 1500, 6000, 0.5), T(4.35), 0.2, 0.18)  # strike
for s in (6.75, 8.2): add(sfx, blip(2093, 0.08, 0.03), T(s), 0, 0.16)
POP = lib('pop'); POPA = lib('pop_agudo')
for i in range(7): add(sfx, POP, T(10.35 + i * 0.15), -0.5 + i / 6, 0.16)
for i in range(7): add(sfx, POPA, T(26.8 + i * 0.11), -0.5 + i / 6, 0.14)
add(sfx, lib('exito'), T(26.8 + 7 * 0.11 + 0.05), 0, 0.16)
sh = np.arange(int(1.4 * SR)) / SR
add(sfx, sum(np.sin(2 * np.pi * f * sh) for f in (2637, 3136, 3951)) * (sh / 1.4) * np.exp(-sh / 0.9) / 3, T(12.6), 0, 0.06)
for s in (15.45, 16.15, 16.75, 17.25, 17.65):
    c = bp(rng.normal(0, 1, int(0.06 * SR)), 2500, 6000) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.015)
    add(sfx, lib('tic'), T(s), 0, 0.30); add(sfx, c, T(s), 0, 0.2)
add(sfx, boom * 0.6, T(18.7), 0, 0.5)
add(sfx, whoosh(0.8, 200, 3000), T(22.95), 0, 0.25)
for s in (24.15, 25.15, 28.55): add(sfx, blip(1046, 0.1, 0.04), T(s), 0, 0.18); add(sfx, blip(1568, 0.1, 0.04), T(s) + 0.05, 0, 0.14)
click = bp(rng.normal(0, 1, int(0.03 * SR)), 1500, 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.006)
add(sfx, lib('clic'), T(29.95), 0, 0.4); add(sfx, blip(2349, 0.25, 0.1), T(30.0), 0, 0.12)

add(sfx, lib('swish'), T(21.7), 0.15, 0.22)

# ---- mix
fade = np.ones(N); fo = int(0.8 * SR); fade[-fo:] = np.linspace(1, 0, fo) ** 2
# small stereo reverb-ish: delays
def verb(x):
    y = x.copy()
    for d, g in ((0.031, .3), (0.047, .25), (0.071, .2), (0.113, .15), (0.157, .1)):
        k = int(d * SR); y[k:, 0] += x[:-k, 1] * g; y[k:, 1] += x[:-k, 0] * g
    return y
mix = verb(mus) * 0.9 + verb(sfx) * 0.8
mix *= fade[:, None]
mix /= np.abs(mix).max() / 0.89
wf.write('bed_v2.wav', SR, (mix * 32767).astype(np.int16))
print('ok', np.abs(mix).mean())
