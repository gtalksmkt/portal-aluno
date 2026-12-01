"""Trilha original sintetizada (sem direitos de terceiros). Uso: python3 music.py <dur_s> <saida.wav>"""
import sys, wave
import numpy as np

SR = 44100
DUR = float(sys.argv[1]); OUT = sys.argv[2]
ARGS = [float(x) for x in sys.argv[3:]]
BPM_, KICK0, HAT0, BASS0, ENDP = (ARGS + [100, 13, 35, 4.5, 6.0][len(ARGS):]) if True else None
N = int(SR * DUR)
t = np.arange(N) / SR
BPM = BPM_; BEAT = 60 / BPM; BAR = 4 * BEAT
rng = np.random.default_rng(7)

def note(n):  # midi -> Hz
    return 440 * 2 ** ((n - 69) / 12)

def onepole(x, cut):
    """Filtro passa-baixa de 1 polo aproximado por convolução com núcleo exponencial."""
    a = np.exp(-2 * np.pi * cut / SR)
    n = int(min(4000, max(8, 7 / (1 - a))))
    k = (1 - a) * a ** np.arange(n)
    return np.convolve(x, k)[:len(x)]

def env_ar(n, a, r):
    e = np.ones(n); na = min(n, max(1, int(a * SR))); nr = min(n, max(1, int(r * SR)))
    e[:na] = np.linspace(0, 1, na)
    if nr < n: e[-nr:] *= np.linspace(1, 0, nr)
    return e

# progressão (Am - F - C - G), 2 compassos cada
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
ROOTS = [45, 41, 48, 43]
CH_LEN = 2 * BAR

L = np.zeros(N); R = np.zeros(N)

# --- pad (dente de serra suave, detune, filtro) ---
pad = np.zeros(N)
nch = int(np.ceil(DUR / CH_LEN))
for k in range(nch):
    s0 = int(k * CH_LEN * SR); s1 = min(N, int((k + 1) * CH_LEN * SR) + int(0.6 * SR))
    if s0 >= N: break
    tt = t[s0:s1] - t[s0]
    seg = np.zeros(s1 - s0)
    for n in CHORDS[k % 4] + [CHORDS[k % 4][0] + 12]:
        for dt in (-0.12, 0.0, 0.11):
            f = note(n) * 2 ** (dt / 12)
            ph = rng.random() * 2 * np.pi
            seg += (2 * ((f * tt + ph / 6.283) % 1) - 1) * 0.06
    seg *= env_ar(len(seg), 1.2, 1.0)
    pad[s0:s1] += seg
pad = onepole(onepole(pad, 900), 1400)
L += pad * 0.9; R += np.roll(pad, 400) * 0.9

# --- pluck (arpejo tipo piano) ---
pl = np.zeros(N)
step = BEAT / 2
for i in range(int(DUR / step)):
    st = i * step
    if st < 0.3: continue
    k = int(st // CH_LEN) % 4
    seq = CHORDS[k] + [CHORDS[k][1] + 12, CHORDS[k][2] + 12]
    n = seq[[0, 2, 1, 3, 2, 4, 1, 3][i % 8]] + 12
    s0 = int(st * SR); ln = int(0.9 * SR); s1 = min(N, s0 + ln)
    tt = np.arange(s1 - s0) / SR
    f = note(n)
    v = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5.5)
    pl[s0:s1] += v * 0.07
L += pl * 0.8; R += np.roll(pl, 900) * 1.0

# --- graves pulsando em colcheias (a partir de 4.5 s) ---
bs = np.zeros(N)
for i in range(int(DUR / (BEAT / 2))):
    st = i * BEAT / 2
    if st < BASS0 or st > DUR - ENDP + 0.5: continue
    k = int(st // CH_LEN) % 4
    s0 = int(st * SR); s1 = min(N, s0 + int(BEAT / 2 * SR))
    tt = np.arange(s1 - s0) / SR
    f = note(ROOTS[k] - 12)
    v = np.tanh(2.2 * np.sin(2 * np.pi * f * tt)) * env_ar(s1 - s0, 0.005, 0.12)
    bs[s0:s1] += v * 0.16
bs = onepole(bs, 380)
L += bs; R += bs

# --- bumbo em semínimas (a partir de 13 s), chimbal a partir de 35 s ---
kick = np.zeros(N); hat = np.zeros(N)
for i in range(int(DUR / BEAT)):
    st = i * BEAT
    if KICK0 <= st <= DUR - ENDP - 0.5:
        s0 = int(st * SR); ln = int(0.35 * SR); s1 = min(N, s0 + ln)
        tt = np.arange(s1 - s0) / SR
        f = 48 + 90 * np.exp(-tt * 28)
        kick[s0:s1] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.42
    if HAT0 <= st <= DUR - ENDP - 0.5:
        s0 = int((st + BEAT / 2) * SR); ln = int(0.06 * SR); s1 = min(N, s0 + ln)
        if s0 < N:
            nz = rng.standard_normal(s1 - s0)
            hat[s0:s1] += (nz - onepole(nz, 6000)) * np.exp(-np.arange(s1 - s0) / SR * 60) * 0.05
L += kick + hat * 0.8; R += kick + hat

# --- riser antes do final + impacto no letreiro ---
end_hit = DUR - ENDP
rs0 = int((end_hit - 3.0) * SR); rs1 = int(end_hit * SR)
nz = rng.standard_normal(rs1 - rs0)
ramp = np.linspace(0, 1, rs1 - rs0) ** 2.5
riser = onepole(nz, 2500) * ramp * 0.35
L[rs0:rs1] += riser; R[rs0:rs1] += riser
s0 = int(end_hit * SR); ln = min(N - s0, int(5.5 * SR)); tt = np.arange(ln) / SR
boom = np.sin(2 * np.pi * np.cumsum(40 + 70 * np.exp(-tt * 10)) / SR) * np.exp(-tt * 1.6) * 0.7
L[s0:s0 + ln] += boom; R[s0:s0 + ln] += boom
# acorde final longo
fin = np.zeros(ln)
for n in [45, 57, 60, 64, 69]:
    fin += np.sin(2 * np.pi * note(n) * tt + 0.3 * np.sin(2 * np.pi * 0.3 * tt)) * 0.05
fin *= np.minimum(1, tt / 0.05) * np.exp(-tt * 0.55)
L[s0:s0 + ln] += fin; R[s0:s0 + ln] += fin

# --- "reverb" simples (eco difuso) ---
def verb(x):
    y = x.copy()
    for d, g in [(0.037, 0.35), (0.053, 0.3), (0.071, 0.25), (0.113, 0.2), (0.167, 0.15), (0.241, 0.1)]:
        y[int(d * SR):] += x[:-int(d * SR)] * g
    return y
L = verb(L); R = verb(R)

# fade in/out e normalização
fade = np.ones(N); fi = int(1.5 * SR); fo = int(2.0 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max())
L = L / peak * 0.89; R = R / peak * 0.89
st = np.stack([L, R], 1)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('ok', OUT, DUR)
