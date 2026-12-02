import numpy as np, scipy.io.wavfile as wf
from scipy.signal import butter, sosfilt
import json
SR = 44100; DUR = 33.0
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

