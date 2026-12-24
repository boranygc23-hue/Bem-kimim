"""Özgün, telifsiz müzik ve efektler. Kullanım: audio.py timeline.json key out.wav [seslendirme klasörü]"""
import json, sys, wave
import numpy as np
tl = json.load(open(sys.argv[1])); key = int(sys.argv[2]); SR = 48000
N = int(tl["duration"] * SR); out = np.zeros((N, 2)); rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(t, s, g=1.0, pan=0.0):
    i = int(t * SR); s = s[: max(0, N - i)]
    out[i:i+len(s), 0] += s * g * (1 - pan) ** .5; out[i:i+len(s), 1] += s * g * (1 + pan) ** .5
def pluck(m, d=1.6):
    x = np.arange(int(d*SR))/SR; f = hz(m)
    return sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*(2.5+2*k))/k**1.4 for k in range(1, 6)) * np.minimum(1, x/.004) * np.minimum(1, (d-x)/.05)
def pad(m, d):
    x = np.arange(int(d*SR))/SR; e = np.minimum(1, x/.8)*np.minimum(1, (d-x)/.8)
    return sum(np.sin(2*np.pi*hz(m+dt)*x + k) for k, dt in enumerate((-.06, 0, .06))) * e / 3
def whoosh(d=.6):
    n = int(d*SR); s = np.convolve(rng.standard_normal(n), np.ones(24)/24, "same")
    return s * np.sin(np.pi*np.arange(n)/n)**2
def thud(f=60, d=.5):
    x = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*x + 12*(1-np.exp(-x*18))/18*4)) * np.exp(-x*8)
cd = next(s for s in tl["shots"] if s["type"] == "countdown"); rv = tl["shots"][-1]
prog = [(0,3,7),(-4,0,3),(3,7,10),(-2,2,5)]; step = .375; t = 0; b = 0
while t < cd["start"] - .01:                       # ipuçları: merak uyandıran minör
    ch = prog[b % 4]; d = min(3.0, cd["start"]-t)
    for n in ch: add(t, pad(key+n, d+.6), .07)
    add(t, pad(key+ch[0]-12, d+.6), .11)
    for k in range(int(d/step)):
        add(t+k*step, pluck(key+12+ch[[0,2,1,2,0,1,2,1][k%8]]), .075, .5*(-1)**k)
        if t > 3.9 and k % 4 == 0: add(t+k*step, thud(), .16)
    t += d; b += 1
for i in range(5):                                 # geri sayım
    add(cd["start"]+i, pluck(key+24, .5), .22); add(cd["start"]+i, thud(70), .4)
    add(cd["start"]+i+.5, pluck(key+12, .3), .09)
add(cd["start"], pad(key-12, 5), .14)
for k, ch in enumerate([(0,4,7,12),(5,9,12,17),(0,4,7,12)]):   # cevap: majör
    s = rv["start"]+[0,3,5.5][k]; d = [3.4,3,2.5][k]
    for n in ch: add(s, pad(key+n, d), .075); add(s+.05*n/4, pluck(key+12+n, 2.4), .12, (n-6)/14)
    add(s, pad(key-12+ch[0], d), .13)
add(rv["start"], thud(50, .9), .6)
for s in tl["shots"][1:]: add(s["start"]-.3, whoosh(), .35)
for c in tl["cues"]: add(c["start"]+.1, pluck(key+19, .5), .05)
wet = np.zeros_like(out)
for dl, g in ((.11,.28),(.19,.2),(.31,.13),(.47,.08)): n=int(dl*SR); wet[n:] += out[:-n, ::-1]*g
out += wet; out[-int(1.2*SR):] *= np.linspace(1, 0, int(1.2*SR))[:, None]
out = np.tanh(out*1.3); out *= .8/np.abs(out).max()
if len(sys.argv) > 4:                              # seslendirme: müzik konuşma altında kısılır
    vo = np.zeros(N); duck = np.ones(N)
    for i, c in enumerate(tl["cues"]):
        with wave.open(f"{sys.argv[4]}/{i:02d}.wav") as w: v = np.frombuffer(w.readframes(-1), "<i2")/32768
        s = int((c["start"]+.25)*SR); v = v[:N-s]; vo[s:s+len(v)] += v; duck[max(0, s-4800):s+len(v)+4800] = .3
    k = int(.18*SR); cs = np.cumsum(np.pad(duck, (k//2+1, k-k//2-1), mode="edge")); duck = np.append((cs[k:]-cs[:-k])/k, duck[-1])[:N]
    out = out*.5*duck[:, None] + 1.5*vo[:, None]; out *= .89/np.abs(out).max()
with wave.open(sys.argv[3], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype("<i2").tobytes())
