"""Original podcast sound identity: intro jingle, transition sting, outro.
Pure synthesis (numpy), F-sharp mixolydian, 100 bpm, so it matches the shorts' music."""
import numpy as np, wave, sys, os

SR = 44100
BPM = 100
BEAT = 60 / BPM

def env_adsr(n, a=0.005, d=0.25, s=0.35, r=0.4, hold=None):
    t = np.arange(n) / SR
    hold = hold if hold is not None else n / SR - r
    e = np.where(t < a, t / a, 1.0)
    dec = np.exp(-(t - a) / max(d, 1e-3)) * (1 - s) + s
    e = np.where(t >= a, dec, e)
    rel = np.clip(1 - (t - hold) / r, 0, 1)
    return e * np.where(t > hold, rel, 1)

def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def rhodes(m, dur, vel=0.5):
    n = int(SR * (dur + 1.2))
    t = np.arange(n) / SR
    f = midi_hz(m)
    mod = np.sin(2 * np.pi * f * 1.0 * t) * 1.2 * np.exp(-t * 6)
    tone = np.sin(2 * np.pi * f * t + mod)
    tone += 0.18 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
    tine = 0.12 * np.sin(2 * np.pi * f * 7.1 * t) * np.exp(-t * 18)
    e = env_adsr(n, a=0.004, d=0.6, s=0.25, r=0.5, hold=dur)
    return (tone + tine) * e * vel

def pluck(m, vel=0.4):
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    f = midi_hz(m)
    saw = 2 * ((f * t) % 1) - 1
    # one-pole lowpass whose cutoff falls quickly: bright attack, soft tail
    out = np.zeros(n)
    y = 0.0
    cut = 0.35 * np.exp(-t * 9) + 0.04
    for i in range(n):
        y += cut[i] * (saw[i] - y)
        out[i] = y
    return out * np.exp(-t * 4.5) * vel

def bass(m, dur, vel=0.5):
    n = int(SR * (dur + 0.2))
    t = np.arange(n) / SR
    f = midi_hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    x = np.tanh(1.6 * x) / np.tanh(1.6)
    return x * env_adsr(n, a=0.006, d=0.3, s=0.7, r=0.15, hold=dur) * vel

def kick(vel=0.8):
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) * vel

def hat(vel=0.15, seed=0):
    rng = np.random.default_rng(seed)
    n = int(SR * 0.08)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude highpass
    return x * np.exp(-np.arange(n) / SR * 60) * vel

def whoosh(dur=0.7, vel=0.18, rising=True, seed=1):
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); y = 0.0
    k = (t / dur) if rising else (1 - t / dur)
    cut = 0.02 + 0.3 * k ** 2
    for i in range(n):
        y += cut[i] * (x[i] - y)
        out[i] = y
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return out * e * vel * 3

def place(buf, sig, at):
    i = int(at * SR)
    j = min(len(buf), i + len(sig))
    if j > i:
        buf[i:j] += sig[: j - i]

# F# mixolydian voicings
Fs = [61, 66, 70, 73]
E = [59, 64, 68, 71]
B = [59, 63, 66, 71]

def chord(buf, notes, at, dur, vel):
    for k, m in enumerate(notes):
        place(buf, rhodes(m, dur, vel * (0.9 if k else 1.0)), at + k * 0.006)

def intro():
    L = 6.2
    buf = np.zeros(int(SR * L))
    b = BEAT
    place(buf, whoosh(0.55, 0.12), 0.0)
    # bar 1: F# stabs on the off-beats, kick on 1 and 3
    t0 = 0.5
    for beat in range(4):
        if beat in (0, 2):
            place(buf, kick(0.75), t0 + beat * b)
        place(buf, hat(0.08, beat), t0 + beat * b + b / 2)
        chord(buf, Fs, t0 + beat * b + b / 2, b * 0.4, 0.16)
    place(buf, bass(42, 2 * b, 0.42), t0)
    place(buf, bass(42, 1.6 * b, 0.42), t0 + 2 * b)
    # bar 2: E then B, a rising pluck motif, landing on F#
    t1 = t0 + 4 * b
    place(buf, kick(0.75), t1)
    chord(buf, E, t1, b * 1.5, 0.17)
    place(buf, bass(40, 1.8 * b, 0.42), t1)
    chord(buf, B, t1 + 2 * b, b * 1.5, 0.17)
    place(buf, bass(47, 1.8 * b, 0.42), t1 + 2 * b)
    place(buf, kick(0.65), t1 + 2 * b)
    for k, m in enumerate([73, 78, 82, 85]):
        place(buf, pluck(m, 0.22), t1 + 2 * b + k * b / 2)
    # land: home chord rings
    t2 = t0 + 8 * b
    place(buf, kick(0.8), t2)
    chord(buf, Fs + [78], t2, 0.9, 0.2)
    place(buf, bass(42, 0.9, 0.45), t2)
    place(buf, pluck(85, 0.2), t2)
    return buf

def sting():
    L = 1.6
    buf = np.zeros(int(SR * L))
    place(buf, whoosh(0.5, 0.09), 0.0)
    place(buf, pluck(78, 0.2), 0.35)
    place(buf, pluck(82, 0.17), 0.35 + BEAT / 2)
    chord(buf, [66, 70, 73], 0.35 + BEAT, 0.3, 0.1)
    return buf

def outro():
    L = 5.6
    buf = np.zeros(int(SR * L))
    b = BEAT
    chord(buf, B, 0.0, 1.6 * b, 0.16)
    place(buf, bass(47, 1.8 * b, 0.38), 0.0)
    for k, m in enumerate([78, 82, 85]):
        place(buf, pluck(m, 0.18), b + k * b / 2)
    place(buf, kick(0.6), 2 * b)
    chord(buf, Fs + [78], 2 * b, 2.2, 0.19)
    place(buf, bass(42, 2.2, 0.4), 2 * b)
    place(buf, pluck(85, 0.16), 2 * b)
    return buf

def write(path, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    # gentle fade at the very end so nothing clicks
    f = int(SR * 0.05)
    x[-f:] *= np.linspace(1, 0, f)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    write(os.path.join(out, 'intro.wav'), intro())
    write(os.path.join(out, 'sting.wav'), sting())
    write(os.path.join(out, 'outro.wav'), outro())
    print('ok')

# --- short versions ---
def intro_short():
    buf = np.zeros(int(SR * 3.0))
    b = BEAT
    place(buf, kick(0.75), 0.0)
    chord(buf, Fs, 0.0, b * 0.45, 0.17)
    place(buf, bass(42, b * 0.9, 0.42), 0.0)
    place(buf, hat(0.08, 1), b / 2)
    for k, m in enumerate([73, 78, 82, 85]):
        place(buf, pluck(m, 0.22), b + k * b / 4)
    place(buf, bass(40, b * 0.9, 0.38), b)
    chord(buf, E, b, b * 0.6, 0.12)
    t2 = 2 * b
    place(buf, kick(0.8), t2)
    chord(buf, Fs + [78], t2, 0.8, 0.2)
    place(buf, bass(42, 0.8, 0.45), t2)
    place(buf, pluck(85, 0.2), t2)
    return buf

def sting_short():
    buf = np.zeros(int(SR * 1.2))
    place(buf, whoosh(0.35, 0.08), 0.0)
    place(buf, pluck(78, 0.2), 0.22)
    place(buf, pluck(82, 0.18), 0.22 + BEAT / 4)
    place(buf, pluck(85, 0.15), 0.22 + BEAT / 2)
    return buf

def outro_short():
    buf = np.zeros(int(SR * 2.8))
    b = BEAT
    chord(buf, B, 0.0, b * 0.8, 0.15)
    place(buf, bass(47, b * 0.9, 0.36), 0.0)
    for k, m in enumerate([78, 82]):
        place(buf, pluck(m, 0.18), b / 2 + k * b / 4)
    place(buf, kick(0.6), b)
    chord(buf, Fs + [78], b, 1.0, 0.19)
    place(buf, bass(42, 1.0, 0.4), b)
    place(buf, pluck(85, 0.16), b)
    return buf
