import numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
SR = 44100; DUR = 31.0; N = int(SR * DUR)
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

# ---- MUSIC
# hook: drone + soft pulse
add(mus, pad([nf('A1'), nf('E2'), nf('A2')], 3.0, 0.3, 0.6, 4, 600), 0.0, 0, 0.9)
for k in range(5): add(mus, blip(nf('E5'), 0.25, 0.08), 0.3 + k * 0.6, (-0.3, 0.3)[k % 2], 0.06)
riser = hp(rng.normal(0, 1, int(0.9 * SR)), 2000) * np.linspace(0, 1, int(0.9 * SR)) ** 3
add(mus, riser, 2.0, 0, 0.05)

beat = 60 / 96
edu = [(['C3', 'E3', 'G3', 'B3'], 3.0), (['A2', 'C3', 'E3', 'G3'], 6.0), (['F2', 'A2', 'C3', 'E3'], 9.0), (['G2', 'B2', 'D3', 'E3'], 12.0)]
for notes, st in edu:
    fr = [nf(n) for n in notes]
    add(mus, pad(fr, 3.0, 0.5, 0.7, 6, 2200), st, 0, 0.75)
    add(mus, pad([fr[0] / 2], 3.0, 0.2, 0.4, 3, 300), st, 0, 0.9)
    arp = [fr[0] * 2, fr[2] * 2, fr[3] * 2, fr[1] * 4, fr[3] * 2, fr[2] * 2]
    for k in range(int(3.0 / (beat / 2))):
        t = st + k * beat / 2
        add(mus, pluck(arp[k % len(arp)]), t, (-0.35, 0.35)[k % 2], 0.10)
        add(mus, pluck(arp[k % len(arp)]) * 0.35, t + beat * 0.75, (0.5, -0.5)[k % 2], 0.10)
t = 6.4
while t < 14.8:
    add(mus, kick(0.5), t); add(mus, hat(), t + beat / 2, 0.2, 0.18); t += beat
# pain
add(mus, pad([nf('A1'), nf('E2'), nf('A2'), nf('C3')], 6.2, 1.0, 1.2, 4, 700), 15.0, 0, 0.9)
t = 15.6
while t < 20.8:
    add(mus, kick(0.55), t); add(mus, kick(0.35), t + 0.22); t += 1.25
add(mus, pad([nf('C3'), nf('E3'), nf('G3')], 1.4, 1.0, 0.8, 5, 1600), 21.2, 0, 0.6)
add(mus, hp(rng.normal(0, 1, int(0.8 * SR)), 3000) * np.linspace(0, 1, int(0.8 * SR)) ** 3, 22.0, 0, 0.05)
# CTA
cta = [(['F2', 'A2', 'C3', 'E3'], 23.0, 2.0), (['G2', 'B2', 'D3', 'G3'], 25.0, 2.0), (['A2', 'C3', 'E3', 'G3'], 27.0, 1.5), (['C3', 'E3', 'G3', 'D4'], 28.5, 2.5)]
for notes, st, d in cta:
    fr = [nf(n) for n in notes]
    add(mus, pad(fr, d, 0.25, 1.2, 7, 2800), st, 0, 0.8)
    add(mus, pad([fr[0] / 2], d, 0.1, 0.6, 3, 300), st, 0, 0.9)
    arp = [fr[0] * 4, fr[2] * 2, fr[3] * 2, fr[1] * 4]
    for k in range(int(d / (beat / 2))):
        tt_ = st + k * beat / 2
        if tt_ > 30.2: break
        add(mus, pluck(arp[k % 4], 0.6, 0.6), tt_, (-0.4, 0.4)[k % 2], 0.11)
t = 23.0
while t < 30.0:
    add(mus, kick(0.5), t); add(mus, hat(), t + beat / 2, 0.2, 0.22); t += beat

# ---- SFX
for tt_ in (2.85, 6.15, 9.85, 11.95, 14.85, 22.75):
    add(sfx, whoosh(0.7), tt_ - 0.25, 0, 0.35)
for tt_ in (0.30, 0.95, 1.55):
    add(sfx, blip(1318, 0.12, 0.05), tt_, 0.1, 0.25); add(sfx, blip(1760, 0.14, 0.06), tt_ + 0.075, 0.1, 0.22)
bt = np.arange(int(0.8 * SR)) / SR
boom = np.sin(2 * np.pi * (50 + 40 * np.exp(-bt / 0.05)) * bt) * np.exp(-bt / 0.25)
add(sfx, boom, 2.22, 0, 0.8); add(sfx, lp(rng.normal(0, 1, int(0.4 * SR)), 900) * np.exp(-np.arange(int(0.4 * SR)) / SR / 0.08), 2.22, 0, 0.3)
for k, s in enumerate([3.1, 3.9, 4.75, 5.3]): add(sfx, blip(880 * (1.12 ** k), 0.1, 0.04), s, 0, 0.12)
add(sfx, whoosh(0.35, 1500, 6000, 0.5), 4.35, 0.2, 0.18)  # strike
for s in (6.75, 8.2): add(sfx, blip(2093, 0.08, 0.03), s, 0, 0.16)
for i in range(7): add(sfx, blip(1568 * 1.06 ** i, 0.07, 0.025), 10.35 + i * 0.15, -0.5 + i / 6, 0.15)
for i in range(7): add(sfx, blip(1568 * 1.06 ** i, 0.07, 0.025), 26.8 + i * 0.11, -0.5 + i / 6, 0.13)
sh = np.arange(int(1.4 * SR)) / SR
add(sfx, sum(np.sin(2 * np.pi * f * sh) for f in (2637, 3136, 3951)) * (sh / 1.4) * np.exp(-sh / 0.9) / 3, 12.6, 0, 0.06)
for s in (15.45, 16.15, 16.75, 17.25, 17.65):
    c = bp(rng.normal(0, 1, int(0.06 * SR)), 2500, 6000) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.015)
    add(sfx, c, s, 0, 0.35); add(sfx, blip(740, 0.12, 0.05), s, 0, 0.15)
add(sfx, boom * 0.6, 18.7, 0, 0.5)
add(sfx, whoosh(0.8, 200, 3000), 22.95, 0, 0.25)
for s in (24.15, 25.15, 28.55): add(sfx, blip(1046, 0.1, 0.04), s, 0, 0.18); add(sfx, blip(1568, 0.1, 0.04), s + 0.05, 0, 0.14)
click = bp(rng.normal(0, 1, int(0.03 * SR)), 1500, 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.006)
add(sfx, click, 29.95, 0, 0.5); add(sfx, blip(2349, 0.25, 0.1), 30.0, 0, 0.12)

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
wf.write('bed.wav', SR, (mix * 32767).astype(np.int16))
print('ok', np.abs(mix).mean())
