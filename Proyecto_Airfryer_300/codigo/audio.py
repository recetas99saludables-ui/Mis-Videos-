import json, numpy as np
from synth import *
W_ = json.load(open('words.json'))
def WT(word, n=0, end=False):
    c = [w for w in W_ if w['w'].strip('.,').lower() == word.lower()]
    return c[n]['t1' if end else 't0']
E0, P0, C0, END = 4.95, 16.75, 23.55, DUR

# ---- MUSICA
# gancho: drone tenso con pulso
add(mus, pad([nf('D2'), nf('A2'), nf('D3')], E0, 0.3, 0.6, 4, 650), 0.0, 0, 0.9)
k = 0
while 0.3 + k * 0.5 < E0 - 0.6:
    add(mus, blip(nf('A4'), 0.22, 0.07), 0.3 + k * 0.5, (-0.3, 0.3)[k % 2], 0.06); k += 1
riser = hp(rng.normal(0, 1, int(1.0 * SR)), 2000) * np.linspace(0, 1, int(1.0 * SR)) ** 3
add(mus, riser, E0 - 1.0, 0, 0.05)
# educacion: acordes calidos + arpegio + bombo suave (98 bpm)
beat = 60 / 98
edu = [['D3', 'F#3', 'A3', 'C#4'], ['B2', 'D3', 'F#3', 'A3'], ['G2', 'B2', 'D3', 'F#3'], ['A2', 'C#3', 'E3', 'A3']]
cd = (P0 - E0) / 4
for ci, notes in enumerate(edu):
    st = E0 + ci * cd; fr = [nf(n) for n in notes]
    add(mus, pad(fr, cd, 0.5, 0.7, 6, 2200), st, 0, 0.75)
    add(mus, pad([fr[0] / 2], cd, 0.2, 0.4, 3, 300), st, 0, 0.9)
for k in range(int((P0 - E0) / (beat / 2))):
    t = E0 + k * beat / 2
    ci = min(3, int((t - E0) / cd)); fr = [nf(n) for n in edu[ci]]
    arp = [fr[0] * 2, fr[2] * 2, fr[3] * 2, fr[1] * 4, fr[3] * 2, fr[2] * 2]
    add(mus, pluck(arp[k % len(arp)]), t, (-0.35, 0.35)[k % 2], 0.10)
    add(mus, pluck(arp[k % len(arp)]) * 0.35, t + beat * 0.75, (0.5, -0.5)[k % 2], 0.10)
t = 8.7
while t < P0 - 0.3:
    add(mus, kick(0.5), t); add(mus, hat(), t + beat / 2, 0.2, 0.18); t += beat
# dolor: drone menor con latido
sw = WT('casa', end=True) + 0.15
add(mus, pad([nf('B1'), nf('F#2'), nf('B2'), nf('D3')], sw - P0 + 0.2, 1.0, 1.2, 4, 700), P0, 0, 0.9)
t = P0 + 0.5
while t < sw - 0.4:
    add(mus, kick(0.55), t); add(mus, kick(0.35), t + 0.22); t += 1.2
add(mus, pad([nf('D3'), nf('F#3'), nf('A3')], C0 - sw, 0.8, 0.8, 5, 1600), sw, 0, 0.6)
add(mus, hp(rng.normal(0, 1, int(0.8 * SR)), 3000) * np.linspace(0, 1, int(0.8 * SR)) ** 3, C0 - 0.85, 0, 0.05)
# CTA: progresion alegre
L = END - C0
cta = [(['G2', 'B2', 'D3', 'F#3'], 0, .25), (['A2', 'C#3', 'E3', 'A3'], .25, .25), (['B2', 'D3', 'F#3', 'A3'], .5, .2), (['D3', 'F#3', 'A3', 'E4'], .7, .3)]
for notes, a_, d_ in cta:
    st, d = C0 + a_ * L, d_ * L; fr = [nf(n) for n in notes]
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

# ---- EFECTOS
for tt_ in (4.95, 12.4, WT('tiempos') - 0.25, WT('no') - 0.2, 16.75, 23.55):
    add(sfx, whoosh(0.7), tt_ - 0.25, 0, 0.32)
for i, tt_ in enumerate([0.30, 0.66, 1.00, 1.32, 1.62, 1.90, 2.16]):          # filas repetidas: mismo tono
    add(sfx, blip(1175, 0.1, 0.04), tt_, 0.1, 0.2); add(sfx, blip(1568, 0.1, 0.04), tt_ + 0.05, 0.1, 0.14)
bt = np.arange(int(0.8 * SR)) / SR
boom = np.sin(2 * np.pi * (50 + 40 * np.exp(-bt / 0.05)) * bt) * np.exp(-bt / 0.25)
tl = WT('lo')
add(sfx, boom, tl, 0, 0.8); add(sfx, lp(rng.normal(0, 1, int(0.4 * SR)), 900) * np.exp(-np.arange(int(0.4 * SR)) / SR / 0.08), tl, 0, 0.3)
add(sfx, blip(880, 0.1, 0.04), WT('se') - 0.1, 0, 0.12)
for k, w in enumerate(['desayuno', 'almuerzo', 'cena', 'snacks', 'postres']):
    add(sfx, blip(880 * (1.122 ** k), 0.1, 0.04), WT(w) - 0.08, -0.3 + k * 0.15, 0.15)
t_c = WT('en')
add(sfx, whoosh(0.5, 800, 5000, 0.5), t_c - 0.15, 0, 0.2)
add(sfx, boom * 0.4, t_c + 0.15, 0, 0.4)
add(sfx, blip(1046, 0.1, 0.04), t_c + 0.7, 0, 0.16); add(sfx, blip(1568, 0.1, 0.04), t_c + 0.75, 0, 0.13)
sh = np.arange(int(1.2 * SR)) / SR
add(sfx, sum(np.sin(2 * np.pi * f * sh) for f in (2637, 3136, 3951)) * np.minimum(1, sh / 0.02) * np.exp(-sh / 0.5) / 3, WT('ideas') - 0.15, 0, 0.08)
ti = WT('tiempos') - 0.1
for k in range(int((WT('no') - 0.3 - ti) / 0.25)):
    add(sfx, bp(rng.normal(0, 1, int(0.02 * SR)), 3000, 7000) * np.exp(-np.arange(int(0.02 * SR)) / SR / 0.004), ti + k * 0.25, 0.2, 0.18)
tn = WT('no')
add(sfx, blip(1318, 0.12, 0.05), tn + 0.2, 0, 0.18); add(sfx, blip(1976, 0.16, 0.06), tn + 0.3, 0, 0.15)
for w in ('comer', 'mismo', 'cada', 'semana'):
    c = bp(rng.normal(0, 1, int(0.06 * SR)), 2500, 6000) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.015)
    add(sfx, c, WT(w) - 0.05, 0, 0.3); add(sfx, blip(660, 0.12, 0.05), WT(w) - 0.05, 0, 0.13)
add(sfx, boom * 0.6, WT('aburre') - 0.05, 0, 0.5)
ta, tc = WT('abandonando'), WT('casa', end=True)
for k in range(12):
    add(sfx, blip(520 * 0.97 ** k, 0.06, 0.02), ta + (tc - ta) * k / 12, 0, 0.12)
add(sfx, boom * 0.5, tc, 0, 0.4)
add(sfx, whoosh(0.8, 200, 3000), C0 - 0.05, 0, 0.25)
for s in (WT('300') - 0.1, WT('recetas') + 0.25, WT('toca') - 0.1):
    add(sfx, blip(1046, 0.1, 0.04), s, 0, 0.18); add(sfx, blip(1568, 0.1, 0.04), s + 0.05, 0, 0.14)
tm = WT('menú') + 0.05
for i in range(0, 30, 3): add(sfx, blip(1318 * 1.03 ** (i / 3), 0.06, 0.02), tm + i * 0.035, -0.5 + i / 30, 0.1)
click = bp(rng.normal(0, 1, int(0.03 * SR)), 1500, 5000) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.006)
tp = WT('link') + 0.05
add(sfx, click, tp, 0, 0.5); add(sfx, blip(2349, 0.25, 0.1), tp + 0.05, 0, 0.12)
add(sfx, blip(1568, 0.2, 0.08), WT('empieza') - 0.1, 0, 0.1); add(sfx, blip(2093, 0.25, 0.1), WT('empieza'), 0, 0.09)

fade = np.ones(N); fo = int(0.9 * SR); fade[-fo:] = np.linspace(1, 0, fo) ** 2
def verb(x):
    y = x.copy()
    for d, g in ((0.031, .3), (0.047, .25), (0.071, .2), (0.113, .15), (0.157, .1)):
        k = int(d * SR); y[k:, 0] += x[:-k, 1] * g; y[k:, 1] += x[:-k, 0] * g
    return y
mix = verb(mus) * 0.9 + verb(sfx) * 0.8
mix *= fade[:, None]; mix /= np.abs(mix).max() / 0.89
wf.write('bed.wav', SR, (mix * 32767).astype(np.int16))
print('ok')
