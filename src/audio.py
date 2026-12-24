"""Özgün fon müziği, gerçek enstrüman örnekleriyle (FluidR3). Kullanım: audio.py timeline.json <umut|uzay> out.wav"""
import json, struct, subprocess, sys, wave
import numpy as np
tl = json.load(open(sys.argv[1])); kind = sys.argv[2]; out = sys.argv[3]; SR = 48000
rng = np.random.default_rng(11); DUR = tl["duration"]
CD = next(s for s in tl["shots"] if s["type"] == "countdown")["start"]; RV = tl["shots"][-1]["start"]; T0 = tl["shots"][0]["end"]; BAR = (CD - T0) / 16
ev = []                                                   # (saniye, bayt) - 1 ms çözünürlüklü MIDI
def prog(ch, p, vol, pan, rev=70):
    ev.append((0, bytes([0xC0 | ch, p])))
    for c, v in ((7, vol), (10, pan), (91, rev), (93, 10)): ev.append((0, bytes([0xB0 | ch, c, v])))
def note(ch, t, n, d, v, h=.008):
    t = max(0, t + rng.normal(0, h)); v = int(np.clip(v + rng.normal(0, 3), 1, 127)); ev.append((t, bytes([0x90 | ch, n, v]))); ev.append((t + d, bytes([0x80 | ch, n, 0])))
def swell(ch, t0, t1, a, b):
    for k in range(25): ev.append((t0 + (t1 - t0) * k / 24, bytes([0xB0 | ch, 11, int(a + (b - a) * k / 24)])))
def pedal(ch, t, d): ev.append((t + .03, bytes([0xB0 | ch, 64, 127]))); ev.append((t + d - .04, bytes([0xB0 | ch, 64, 0])))
PNO, STR, CEL, HRN, PIZ, TIM, HRP, CHO = range(8)
prog(PNO, 0, 104, 60); prog(STR, 48, 88, 72, 90); prog(CEL, 42, 100, 46, 80); prog(HRN, 60, 88, 50, 95); prog(PIZ, 45, 84, 82, 70); prog(TIM, 47, 100, 60, 80); prog(HRP, 46, 88, 90, 85); prog(CHO, 52, 60, 64, 110)
bar = lambda i: T0 + i * BAR
def pad(t, d, ns, v, ch=STR):
    for n in ns: note(ch, t, n, d + .15, v, .015)
if kind == "umut":                                        # Teresa: sakin piyano, çello, sıcak yaylı
    A = dict(Am=(45, 57, 60, 64), F=(41, 57, 60, 65), C=(48, 55, 60, 64), G=(43, 55, 59, 62), Dm=(50, 57, 62, 65), E=(40, 56, 59, 64), Em=(40, 55, 59, 64))
    P = "Am F C G Am F Dm E Am F C G F G Am E".split()
    M = [(0, 76, 2), (2, 74, 1), (3, 72, 1), (4, 69, 3), (7, 72, 1), (8, 76, 2), (10, 79, 2), (12, 74, 4), (16, 72, 2), (18, 76, 1), (19, 74, 1), (20, 72, 2), (22, 69, 2), (24, 65, 2), (26, 69, 2), (28, 68, 4),
         (32, 76, 2), (34, 81, 2), (36, 79, 2), (38, 77, 2), (40, 76, 3), (43, 79, 1), (44, 74, 4), (48, 77, 2), (50, 81, 2), (52, 79, 2), (54, 74, 2), (56, 76, 2), (58, 72, 2), (60, 71, 4)]
    for k, n in enumerate((57, 64, 69, 72, 76, 72, 69, 64)): note(PNO, .1 + k * .48, n, 1.6, 48 + k)
    note(PNO, .1, 45, 3.8, 50); pedal(PNO, .05, T0 - .05)
    for i, c in enumerate(P):
        b, *u = A[c]; t = bar(i); g = i / 15; pedal(PNO, t, BAR); note(PNO, t, b, BAR, 56 + 12 * g)
        for k, j in enumerate((0, 1, 2, 1, 0, 1, 2, 1)): note(PNO, t + (k + .02) * BAR / 8, u[j], BAR / 3, 40 + 14 * g + (5 if k % 4 == 0 else 0))
        if i >= 4: pad(t, BAR, u, 46 + 20 * g); note(STR, t, b, BAR + .1, 44 + 18 * g)
    for q, n, d in M:
        t = T0 + q * BAR / 4
        if q < 32: note(PNO, t, n, d * BAR / 4 * 1.1, 66 + q * .4)
        else: note(PNO, t, n, d * BAR / 4, 70)
        if q >= 16: note(CEL, t, n - 12, d * BAR / 4 + .05, 62 + q * .35, .015)
    swell(STR, bar(4), CD, 70, 118); END = [(0, 2, (41, 57, 60, 65, 69)), (2, 2, (43, 59, 62, 67, 71)), (4, 4, (36, 55, 60, 64, 72))]
    TOP = [(0, 77), (1, 81), (2, 79), (3, 83), (4, 84)]; TICK = (69, 64)
else:                                                     # Gagarin: nabız gibi yaylı, korno, timpani
    A = dict(Em=(40, 52, 55, 59), C=(36, 52, 55, 60), G=(43, 50, 55, 59), D=(38, 50, 54, 57), Am=(45, 52, 57, 60), B=(35, 51, 54, 59))
    P = "Em Em C D Em G C D Em C G D Am C D B".split()
    M = [(16, 71, 3), (19, 74, 1), (20, 71, 2), (22, 67, 2), (24, 64, 3), (27, 67, 1), (28, 66, 4), (32, 71, 2), (34, 76, 2), (36, 72, 3), (39, 71, 1), (40, 71, 2), (42, 74, 2), (44, 69, 4), (48, 72, 2), (50, 76, 2), (52, 76, 3), (55, 79, 1), (56, 78, 4), (60, 75, 4)]
    pad(.05, T0, (40, 47, 52), 50); swell(STR, 0, T0, 40, 95)
    for k, n in enumerate((64, 71, 76, 79, 83)): note(HRP, .3 + k * .7, n, 2, 62)
    for i, c in enumerate(P):
        b, *u = A[c]; t = bar(i); g = i / 15; note(PNO, t, b, BAR, 58 + 24 * g); note(PNO, t, b - 12 if b > 38 else b, BAR, 50 + 22 * g); pedal(PNO, t, BAR)
        for k, j in enumerate((0, 1, 2, 1, 0, 1, 2, 1)):
            n = u[j] + 12; note(PIZ, t + k * BAR / 8, n, .3, 58 + 22 * g + (10 if k % 4 == 0 else 0)); 
            if i >= 2: note(PNO, t + k * BAR / 8, n, .4, 40 + 22 * g)
        if i >= 4: pad(t, BAR, u, 48 + 30 * g); note(STR, t, b, BAR + .1, 50 + 28 * g)
        if i >= 8: note(TIM, t, b if b >= 38 else b + 12, 1, 60 + 26 * g); note(TIM, t + BAR * .75, b if b >= 38 else b + 12, .6, 44 + 22 * g)
        if i >= 12: pad(t, BAR, [n + 12 for n in u], 50 + 14 * g, CHO)
    for q, n, d in M:
        t = T0 + q * BAR / 4; note(HRN, t, n - 12, d * BAR / 4 + .05, 66 + q * .5, .015)
        if q >= 32: note(CEL, t, n - 12, d * BAR / 4 + .05, 64 + q * .4, .015); note(STR, t, n, d * BAR / 4 + .05, 60 + q * .4, .015)
    swell(STR, bar(4), CD, 75, 122); END = [(0, 2, (36, 55, 60, 64, 67)), (2, 2, (38, 57, 62, 66, 69)), (4, 4, (31, 55, 59, 62, 67))]
    TOP = [(0, 79), (1, 76), (2, 78), (3, 81), (4, 83)]; TICK = (76, 71)
# geri sayım: müzik geri çekilir, her saniye bir vuruş, yaylılar yükselir
root = 40; swell(STR, CD, CD + .1, 60, 50); swell(STR, CD + .2, RV, 45, 120)
pad(CD, RV - CD, (root, root + 7, root + 12, root + 19), 56)
for k in range(5):
    note(PIZ, CD + k, TICK[0], .4, 84 + 5 * k, .001); note(PNO, CD + k, TICK[0], .5, 62 + 6 * k, .001); note(PIZ, CD + k + .5, TICK[1], .3, 52 + 4 * k, .001); note(TIM, CD + k, 40, .6, 56 + 9 * k, .001)
for k in range(12): note(TIM, RV - 1 + k / 12, 43, .1, 40 + 5 * k)
# cevap: majör çözülme
S = (DUR - RV) / 8; swell(STR, RV, RV + 5 * S, 115, 122); swell(STR, RV + 5 * S, DUR - .3, 120, 50)
for a, d, (b, *u) in END:
    t = RV + a * S; note(PNO, t, b, d * S, 84); note(STR, t, b, d * S, 80); pad(t, d * S, u, 78); pad(t, d * S, u[:3], 62 if kind == "uzay" else 50, HRN); pedal(PNO, t, d * S)
    for k in range(int(d * 2)): note(PNO, t + k * S / 2, (u + u[::-1])[k % 8], S, 62); note(HRP, t + k * S / 2, (u + u[::-1])[k % 8] + 12, S, 56)
    if kind == "uzay": note(TIM, t, b + 12 if b < 38 else b, 1, 92)
for a, n in TOP: note(PNO, RV + a * S, n, S * 1.4, 80); note(CEL, RV + a * S, n - 12, S * (1.02 if a < 4 else 3), 78, .01)
ev.sort(key=lambda x: x[0]); trk = b"\xff\x51\x03" + (1000000).to_bytes(3, "big"); trk = b"\x00" + trk; last = 0
def vlq(n):
    r = [n & 127]
    while n := n >> 7: r.append(n & 127 | 128)
    return bytes(r[::-1])
for t, b in ev: k = round(t * 1000); trk += vlq(k - last) + b; last = k
trk += b"\x00\xff\x2f\x00"; open(out + ".mid", "wb").write(b"MThd" + struct.pack(">IHHH", 6, 0, 1, 1000) + b"MTrk" + struct.pack(">I", len(trk)) + trk)
subprocess.run(["fluidsynth", "-ni", "-q", "-r", str(SR), "-g", "0.5", "-o", "synth.reverb.room-size=0.8", "-o", "synth.reverb.level=0.7", "-o", "synth.polyphony=512", "-F", out + ".raw.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", out + ".mid"], check=True, stdout=subprocess.DEVNULL)
with wave.open(out + ".raw.wav") as w: x = np.frombuffer(w.readframes(-1), "<i2").reshape(-1, 2) / 32768
N = int(DUR * SR); x = np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
# salon yankısı
L = int(2.4 * SR); k = np.arange(L) / SR; m = N + L; ir = rng.standard_normal((L, 2)) * np.exp(-k * 2.9)[:, None] * np.minimum(1, k / .02)[:, None]
f = np.fft.rfft(ir, m, axis=0); fr = np.fft.rfftfreq(m, 1 / SR); f *= (1 / (1 + (fr / 3200) ** 2) * (fr > 160))[:, None]
wet = np.fft.irfft(np.fft.rfft(x, m, axis=0) * f, m, axis=0)[:N]; x = x + wet * (.32 * np.sqrt((x ** 2).mean()) / np.sqrt((wet ** 2).mean()))
# seviye dengeleme: kısık giriş telefonda da duyulsun, yükseliş korunsun
w = int(2 * SR); e = np.cumsum(np.pad((x ** 2).mean(1), (w, w), mode="edge")); e = np.sqrt((e[w + w // 2:][:N] - e[w // 2:][:N]) / w); x *= ((np.median(e) / np.maximum(e, .15 * np.median(e))) ** .5)[:, None]
x[int(RV * SR):] *= 1.25
x[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR))[:, None]; q = int(1.6 * SR); x[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None]
x *= .125 / np.sqrt((x ** 2).mean()); h = np.abs(x) > .5; x[h] = np.sign(x[h]) * (.5 + .33 * np.tanh((np.abs(x[h]) - .5) / .33))   # yumuşak tepe sınırı
with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
