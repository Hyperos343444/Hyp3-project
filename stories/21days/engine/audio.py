"""TTS (edge-tts, cached), synthesized SFX, ambience and procedural music."""
import asyncio
import hashlib
import os
import subprocess
import numpy as np

SR = 44100
CACHE = os.environ.get('TTS_CACHE', '/tmp/tts_cache')
os.makedirs(CACHE, exist_ok=True)

try:
    import certifi
    if os.path.exists('/root/.ccr/ca-bundle.crt'):
        certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
except Exception:
    pass


def _key(voice, text):
    return hashlib.md5(repr((voice, text)).encode()).hexdigest()


async def _tts_one(sem, voice, text, path):
    import edge_tts
    v, pitch, rate = voice
    async with sem:
        for attempt in range(5):
            try:
                c = edge_tts.Communicate(text, v, rate=f'{rate:+d}%', pitch=f'{pitch:+d}Hz')
                await c.save(path + '.mp3')
                os.replace(path + '.mp3', path)
                return
            except Exception as e:  # network hiccup
                await asyncio.sleep(1.5 * (attempt + 1))
        raise RuntimeError('tts failed: ' + text)


def tts_batch(items):
    """items: list of (voice, text). Returns dict key->wav array (float32 mono SR)."""
    todo = []
    for voice, text in items:
        p = os.path.join(CACHE, _key(voice, text) + '.mp3')
        if not os.path.exists(p):
            todo.append((voice, text, p))
    if todo:
        async def run():
            sem = asyncio.Semaphore(3)
            await asyncio.gather(*[_tts_one(sem, v, t, p) for v, t, p in todo])
        asyncio.run(run())
    out = {}
    for voice, text in items:
        k = _key(voice, text)
        wp = os.path.join(CACHE, k + '.f32')
        if not os.path.exists(wp):
            mp = os.path.join(CACHE, k + '.mp3')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp, '-ac', '1', '-ar', str(SR),
                            '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
                                   'silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                            '-f', 'f32le', wp], check=True)
        out[(voice, text)] = np.fromfile(wp, np.float32)
    return out


def envelope(wav, fps):
    hop = int(SR / fps)
    n = len(wav) // hop + 1
    e = np.zeros(n, np.float32)
    for i in range(n):
        seg = wav[i * hop:(i + 1) * hop]
        if len(seg):
            e[i] = np.sqrt(np.mean(seg ** 2))
    pk = np.percentile(e[e > 0], 90) if np.any(e > 0) else 1
    return np.clip(e / (pk + 1e-6), 0, 1.2)


# ------------------------------------------------------------------ dsp helpers
RNG = np.random.default_rng(1)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vectorised one-pole via lfilter-like loop in numpy chunks
    from itertools import accumulate  # noqa
    b = 1 - a
    for i in range(len(x)):
        acc = b * x[i] + a * acc
        y[i] = acc
    return y


def lp_fast(x, cutoff):
    """FFT brickwall-ish lowpass (smooth rolloff)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, n).astype(np.float32)


def bp_fast(x, lo, hi):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / lo) ** 4))
    return np.fft.irfft(X, n).astype(np.float32)


def noise(d):
    return RNG.standard_normal(int(d * SR)).astype(np.float32)


def pink(d):
    n = int(d * SR)
    X = np.fft.rfft(RNG.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1
    X /= np.sqrt(f)
    y = np.fft.irfft(X, n)
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def adsr(n, a=0.005, r=0.1):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr and nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


# ------------------------------------------------------------------ sfx
def sfx_kick(power=1.0):
    t = t_(0.25)
    f = 90 * np.exp(-t * 18) + 55
    thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 22)
    click = bp_fast(noise(0.25), 800, 4000) * np.exp(-t * 90) * 0.6
    return (thump * 0.9 + click) * power


def sfx_bounce():
    return sfx_kick(0.35)


def sfx_net():
    t = t_(0.7)
    n = bp_fast(noise(0.7), 1500, 7000) * np.exp(-t * 6) * 0.35
    rattle = np.sin(2 * np.pi * 180 * t) * np.exp(-t * 9) * 0.25
    return n + rattle


def sfx_whistle(dur=0.7, trill=True):
    t = t_(dur)
    vib = 1 + (0.03 * np.sign(np.sin(2 * np.pi * 28 * t)) if trill else 0)
    ph = 2 * np.pi * np.cumsum(2950 * vib) / SR
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph)
    breath = bp_fast(noise(dur), 2000, 6000) * 0.15
    e = adsr(len(t), 0.02, 0.12)
    return (tone * 0.5 + breath) * e


def sfx_step(kind='grass', i=0):
    t = t_(0.09)
    lo, hi = (300, 2500) if kind == 'grass' else (600, 5000)
    g = 0.22 if kind == 'grass' else 0.3
    return bp_fast(noise(0.09), lo, hi) * np.exp(-t * 55) * g * (0.8 + 0.4 * ((i * 37) % 10) / 10)


def sfx_thud():
    t = t_(0.4)
    f = 70 * np.exp(-t * 10) + 40
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) + bp_fast(noise(0.4), 200, 3000) * np.exp(-t * 15) * 0.5


def sfx_cheer(dur=3.0, size=1.0):
    t = t_(dur)
    base = bp_fast(pink(dur), 300, 3000)
    # many voices "hey" formants
    v = np.zeros_like(t, dtype=np.float32)
    for k in range(18):
        f0 = 180 + RNG.random() * 250
        st = RNG.random() * 0.4
        env = np.clip((t - st) * 4, 0, 1) * np.exp(-np.clip(t - st - 0.6, 0, None) * 1.2)
        v += np.sin(2 * np.pi * f0 * t + 3 * np.sin(2 * np.pi * 5 * t)) * env * 0.05
    env = np.clip(t * 3, 0, 1) * np.clip((dur - t) * 1.5, 0, 1)
    return (base * 0.8 + v) * env * size


def sfx_paper():
    return bp_fast(noise(0.35), 2000, 9000) * np.exp(-t_(0.35) * 8) * 0.25


def sfx_door():
    t = t_(0.4)
    return sfx_thud()[:len(t)] * 0.6 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 20) * 0.1


def sfx_whoosh():
    d = 0.6
    t = t_(d)
    n = noise(d)
    out = np.zeros_like(n)
    # sweeping band
    for k in range(6):
        seg = slice(int(k * len(n) / 6), int((k + 1) * len(n) / 6))
        lo = 400 + 300 * k
        out[seg] = bp_fast(n, lo, lo * 3)[seg]
    return out * np.sin(np.pi * t / d) * 0.4


def sfx_heartbeat():
    t = t_(0.9)
    b = np.sin(2 * np.pi * 50 * t) * (np.exp(-t * 25) + np.exp(-np.clip(t - 0.22, 0, None) * 25) * (t > 0.22) * 0.8)
    return b * 0.9


def sfx_laugh_bg():
    return sfx_cheer(1.5, 0.35)


def sfx_chalk():
    return bp_fast(noise(0.5), 3000, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t_(0.5))) * 0.2


def sfx_pencil():
    return bp_fast(noise(0.6), 2500, 8000) * 0.1


def sfx_bell():
    t = t_(2.5)
    out = np.zeros_like(t)
    for i, f in enumerate([880, 1320, 1760]):
        out += np.sin(2 * np.pi * f * t) * np.exp(-t * (2 + i)) / (i + 1)
    return out * 0.25


def sfx_meow(pitch=1.0, dur=0.7):
    t = t_(dur)
    u = t / dur
    f0 = (560 + 380 * np.sin(np.pi * np.clip(u * 1.3, 0, 1)) - 120 * u) * pitch
    ph = 2 * np.pi * np.cumsum(f0) / SR
    v = sum(np.sin(ph * k) / k * (1.0 if k < 4 else 0.4) for k in range(1, 8))
    form = bp_fast(v.astype(np.float32), 500 * pitch, 3500 * pitch)
    env = np.sin(np.pi * u) ** 0.6
    return form * env * 0.5


def sfx_hiss():
    t = t_(0.8)
    return bp_fast(noise(0.8), 2500, 9000) * np.minimum(1, t * 20) * np.exp(-t * 2.5) * 0.4


SFX = dict(meow=sfx_meow, kitten=lambda: sfx_meow(1.7, 0.35), hiss=sfx_hiss,kick=sfx_kick, bounce=sfx_bounce, net=sfx_net, whistle=sfx_whistle,
           whistle_short=lambda: sfx_whistle(0.35, False), thud=sfx_thud, cheer=sfx_cheer,
           paper=sfx_paper, door=sfx_door, whoosh=sfx_whoosh, heartbeat=sfx_heartbeat,
           laugh=sfx_laugh_bg, chalk=sfx_chalk, bell=sfx_bell, pencil=sfx_pencil)


# ------------------------------------------------------------------ ambience
def ambience(kind, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    if kind in ('field', 'field_evening', 'dawn', 'bleachers'):
        wind = lp_fast(pink(dur), 500) * 0.25
        wind *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t + 1)
        out += wind
        nb = {'field': 10, 'dawn': 22, 'field_evening': 5, 'bleachers': 6}[kind]
        for k in range(int(nb * dur / 10)):
            st = RNG.random() * (dur - 1)
            out += _bird(st, n)
        if kind == 'field':
            # distant kids playing
            out += bp_fast(pink(dur), 400, 2500) * 0.05
    if kind in ('field_evening', 'night'):
        cr = np.sin(2 * np.pi * 4600 * t) * (np.sin(2 * np.pi * 30 * t) > 0.3) * \
             (np.sin(2 * np.pi * 0.9 * t) > -0.2) * 0.025
        out += cr * (0.5 if kind == 'field_evening' else 1.0)
        out += lp_fast(pink(dur), 300) * 0.12
    if kind == 'classroom':
        out += lp_fast(pink(dur), 250) * 0.10
        out += bp_fast(pink(dur), 300, 2000) * 0.03
        for k in range(int(dur * 0.4)):
            out += _bird(RNG.random() * (dur - 1), n) * 0.5
    if kind == 'indoor':
        out += lp_fast(pink(dur), 250) * 0.10
        out += bp_fast(pink(dur), 300, 2000) * 0.03
    if kind == 'canteen':
        out += bp_fast(pink(dur), 250, 2500) * 0.22
        for k in range(int(dur * 1.2)):
            st = RNG.random() * (dur - 0.3)
            i0 = int(st * SR)
            c = np.sin(2 * np.pi * (2500 + RNG.random() * 2000) * t[:6000]) * np.exp(-t[:6000] * 40) * 0.05
            out[i0:i0 + len(c)] += c[:max(0, n - i0)]
    if kind == 'rain':
        out += bp_fast(noise(dur), 800, 9000) * 0.12 + lp_fast(pink(dur), 400) * 0.2
    if kind == 'stadium':
        out += bp_fast(pink(dur), 250, 3000) * 0.35 * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t))
    return out


def _bird(st, n):
    out = np.zeros(n, np.float32)
    i0 = int(st * SR)
    f0 = 2800 + RNG.random() * 2500
    for c in range(int(2 + RNG.random() * 4)):
        d = 0.08 + RNG.random() * 0.06
        tt = np.arange(int(d * SR)) / SR
        f = f0 + 1500 * np.sin(np.pi * tt / d) * (1 if c % 2 else -0.5)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) * 0.04
        j = i0 + int(c * 0.13 * SR)
        if j + len(s) < n:
            out[j:j + len(s)] += s
    return out


# ------------------------------------------------------------------ music
A4 = 440.0
NOTE = {'C': -9, 'C#': -8, 'Db': -8, 'D': -7, 'Eb': -6, 'E': -5, 'F': -4, 'F#': -3, 'Gb': -3, 'G': -2,
        'Ab': -1, 'A': 0, 'Bb': 1, 'B': 2}


def nf(name, octave):
    return A4 * 2 ** ((NOTE[name] + (octave - 4) * 12) / 12)


def chord(root, kind, octave=3):
    r = NOTE[root] + (octave - 4) * 12
    iv = {'maj': [0, 4, 7], 'min': [0, 3, 7], 'sus2': [0, 2, 7], 'maj7': [0, 4, 7, 11],
          'min7': [0, 3, 7, 10], 'add9': [0, 4, 7, 14]}[kind]
    return [A4 * 2 ** ((r + i) / 12) for i in iv]


def piano(f, d, vel=0.5):
    t = t_(d)
    out = np.zeros_like(t)
    for h, a in enumerate([1, 0.5, 0.28, 0.14, 0.08, 0.05]):
        out += np.sin(2 * np.pi * f * (h + 1) * t * (1 + 0.0004 * h)) * a * np.exp(-t * (1.6 + h * 1.2))
    out *= adsr(len(t), 0.004, 0.08)
    return out * vel


def pad(freqs, d, bright=1.0):
    t = t_(d)
    out = np.zeros_like(t)
    for f in freqs:
        for det in (-0.25, 0.25):
            ff = f * 2 ** (det / 100 * 8)
            for h in range(1, 7):
                out += np.sin(2 * np.pi * ff * h * t + h) / h * (bright ** (h - 1)) * 0.5
    e = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 0.9)
    return out / len(freqs) * e * 0.18


def pluck(f, d, vel=0.4):
    t = t_(d)
    out = np.zeros_like(t)
    for h, a in enumerate([1, 0.6, 0.3, 0.2]):
        out += np.sin(2 * np.pi * f * (h + 1) * t) * a * np.exp(-t * (7 + h * 5))
    return out * adsr(len(t), 0.002, 0.03) * vel


def kickdrum():
    t = t_(0.3)
    f = 120 * np.exp(-t * 30) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)


def snare():
    t = t_(0.2)
    return bp_fast(noise(0.2), 1000, 6000) * np.exp(-t * 22) * 0.5 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.3


def hat():
    t = t_(0.06)
    return bp_fast(noise(0.06), 6000, 14000) * np.exp(-t * 80) * 0.25


def put(buf, x, at):
    i = int(at * SR)
    if i < 0:
        x = x[-i:]
        i = 0
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i]


MOODS = {
    # bpm, progression [(root, kind)], layers
    'tense': (72, [('D', 'min'), ('Bb', 'maj'), ('G', 'min'), ('A', 'min')], 'pad_pulse'),
    'pressure': (90, [('E', 'min'), ('C', 'maj'), ('E', 'min'), ('B', 'min')], 'clock'),
    'light': (112, [('C', 'maj'), ('G', 'maj'), ('A', 'min'), ('F', 'maj')], 'plucky'),
    'warm': (76, [('F', 'maj'), ('C', 'maj'), ('D', 'min'), ('Bb', 'maj')], 'piano_arp'),
    'sad': (62, [('A', 'min'), ('F', 'maj'), ('C', 'maj'), ('E', 'min')], 'piano_sparse'),
    'hope': (84, [('C', 'maj'), ('G', 'maj'), ('A', 'min'), ('F', 'maj')], 'hope'),
    'drive': (104, [('G', 'maj'), ('D', 'maj'), ('E', 'min'), ('C', 'maj')], 'drive'),
    'sneaky': (100, [('A', 'min'), ('E', 'min'), ('F', 'maj'), ('E', 'maj')], 'plucky'),
    'title': (70, [('A', 'min'), ('F', 'maj'), ('C', 'maj'), ('G', 'maj')], 'title'),
}


def music(mood, dur, seed=0):
    bpm, prog, style = MOODS[mood]
    beat = 60 / bpm
    bar = beat * 4
    n = int((dur + 2) * SR)
    buf = np.zeros(n, np.float32)
    rng = np.random.default_rng(seed)
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        root, kind = prog[b % len(prog)]
        t0 = b * bar
        ch = chord(root, kind, 3)
        bass = nf(root, 2)
        if style in ('pad_pulse', 'title', 'hope', 'sad', 'warm', 'clock'):
            put(buf, pad(ch, bar + 0.6, 0.55 if style != 'hope' else 0.7), t0)
        if style == 'pad_pulse':
            for k in range(8):
                put(buf, piano(bass, beat * 0.6, 0.18), t0 + k * beat / 2)
        if style == 'clock':
            for k in range(8):
                put(buf, hat() * (1.6 if k % 2 == 0 else 0.8), t0 + k * beat / 2)
            put(buf, piano(bass, bar, 0.25), t0)
        if style == 'title':
            for k, f in enumerate(chord(root, kind, 4)):
                put(buf, piano(f, 2.5, 0.22), t0 + k * beat)
        if style == 'piano_arp':
            arp = chord(root, kind, 4) + [chord(root, kind, 5)[0]]
            for k in range(8):
                put(buf, piano(arp[[0, 1, 2, 3, 2, 1, 2, 3][k]], 1.6, 0.17), t0 + k * beat / 2)
            put(buf, piano(bass, bar, 0.22), t0)
        if style == 'piano_sparse':
            mel = chord(root, kind, 4)
            put(buf, piano(bass, bar, 0.22), t0)
            put(buf, piano(mel[2], 2.5, 0.2), t0 + beat)
            put(buf, piano(mel[1], 2.5, 0.16), t0 + beat * 2.5)
        if style == 'plucky':
            pat = [1, 0, 1, 1, 0, 1, 1, 0]
            notes = chord(root, kind, 4)
            for k in range(8):
                if pat[k]:
                    put(buf, pluck(notes[(k * 2) % 3], 0.3, 0.22), t0 + k * beat / 2)
            put(buf, pluck(bass, 0.5, 0.35), t0)
            put(buf, pluck(bass, 0.5, 0.3), t0 + beat * 2)
            for k in range(8):
                put(buf, hat() * 0.7, t0 + k * beat / 2 + beat / 4)
        if style == 'hope':
            notes = chord(root, kind, 4) + [chord(root, kind, 5)[0]]
            for k in range(8):
                put(buf, piano(notes[[0, 2, 1, 3, 2, 1, 3, 2][k]], 1.4, 0.15), t0 + k * beat / 2)
            put(buf, piano(bass, bar, 0.25), t0)
            if b >= 2:
                for k in range(4):
                    put(buf, kickdrum() * 0.25, t0 + k * beat)
        if style == 'drive':
            put(buf, pad(ch, bar + 0.4, 0.6) * 0.7, t0)
            for k in range(4):
                put(buf, kickdrum() * 0.45, t0 + k * beat)
                put(buf, hat(), t0 + k * beat + beat / 2)
            put(buf, snare() * 0.5, t0 + beat)
            put(buf, snare() * 0.5, t0 + beat * 3)
            for k in range(8):
                put(buf, pluck(chord(root, kind, 4)[k % 3], 0.25, 0.15), t0 + k * beat / 2)
            put(buf, pluck(bass, 0.4, 0.4), t0)
    buf = buf[:int(dur * SR)]
    pk = np.abs(buf).max() + 1e-9
    return buf / pk
