#!/usr/bin/env python3
"""Génère les voix françaises (TTS hors ligne), les bruitages, la musique,
le mixage final (soundtrack.wav) et la chronologie (timeline.json)
qui pilote l'animation 3D.

  python3 make_audio.py                       -> vidéo 1 (script intégré), sortie build/
  python3 make_audio.py scripts/v6.json       -> sortie build/v6/

Dépendances : pico2wave (libttspico-utils), espeak-ng + mbrola-fr1, ffmpeg, numpy.
"""
import json
import os
import subprocess
import wave

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
VOX = os.path.join(BUILD, "voix")
MUSIC = "pop"
VOICES = {
    "PAPA": {'engine': 'kokoro', 'voice': {'ff_siwis': 0.4, 'am_michael': 0.6}, 'speed': 0.84, 'pitch': -2},
    "EMMA": {'engine': 'kokoro', 'voice': 'ff_siwis', 'speed': 0.86, 'pitch': 2},
    "LEA": {'engine': 'kokoro', 'voice': {'ff_siwis': 0.7, 'bf_emma': 0.3}, 'speed': 0.86, 'pitch': 1},
}
rng = np.random.default_rng(7)
# respirations minimales (en s) : avant la 1re réplique d'une scène, entre deux répliques, après la dernière
PRE_MIN, GAP_MIN, POST_MIN = 0.2, 0.35, 0.3

# ---------------------------------------------------------------- script
# speaker: PAPA / EMMA / LEA ; say = texte prononcé ; cap = sous-titre affiché
SCENES = [
    dict(id="s1_papa", pre=0.35, post=0.35, lines=[
        dict(who="PAPA", say="Emma ! Contrôle de SVT demain, huit heures. Tu as révisé ?",
             cap="Emma ! Contrôle de SVT demain 8h. T'as révisé ?"),
    ]),
    dict(id="s2_emma", pre=0.15, post=0.7, sfx=[("door", -0.45)], lines=[
        dict(who="EMMA", say="Trop facile, papa ! Tout est sous contrôle.",
             cap="Trop facile papa ! Tout est sous contrôle 😎"),
    ]),
    dict(id="s3_panique", pre=0.9, post=0.35, sfx=[("books", 0.05)], lines=[
        dict(who="EMMA", say="Bon... en vrai, j'ai rien révisé du tout. Je suis morte.",
             cap="Bon… en vrai j'ai RIEN révisé. Je suis morte 💀"),
    ]),
    dict(id="s4_sos", pre=0.0, post=0.0, min=2.8,
         sfx=[("typing", 0.15), ("send", 1.75)], lines=[]),
    dict(id="s5_lea", pre=0.45, post=0.3, sfx=[("pop", 0.0)], lines=[
        dict(who="LEA", say="Respire ! Tu connais pas Révizap ?",
             cap="Respire ! Tu connais pas RéviZap ?"),
        dict(who="EMMA", say="Révi quoi ?", cap="Révi-quoi ?? 🤨", gap=0.2),
    ]),
    dict(id="s6_etapes", pre=0.2, post=0.4, lines=[
        dict(who="LEA", say="Un : tu prends ton cours en photo.",
             cap="1 : tu prends ton cours en photo 📸", sfx="shutter"),
        dict(who="LEA", say="Deux : l'appli le transforme en quiz.",
             cap="2 : l'appli le transforme en quiz", gap=0.3, sfx="whoosh"),
        dict(who="LEA", say="Trois : tu réponds, tu gagnes des points. Comme un jeu !",
             cap="3 : tu réponds, tu gagnes des XP. Comme un jeu 🎮", gap=0.3, sfx="ding"),
    ]),
    dict(id="s7_montage", pre=2.7, post=0.4, min=6.0,
         sfx=[("ding", 0.55), ("pop", 0.75), ("ding", 1.75), ("pop", 1.95), ("ding", 2.95), ("pop", 3.15)],
         lines=[
             dict(who="EMMA", say="Attends... c'est grave addictif, ce truc !",
                  cap="Attends… c'est GRAVE addictif ce truc 😳"),
         ]),
    dict(id="s8_note", pre=1.3, post=0.6, sfx=[("whoosh", 0.1), ("stamp", 0.9)], lines=[
        dict(who="EMMA", say="Dix-huit sur vingt ?!", cap="18/20 ?!! 🤯"),
    ]),
    dict(id="s9_cuisine", pre=0.3, post=0.6, lines=[
        dict(who="PAPA", say="Dix-huit ?! Mais... tu as révisé quand, toi ?",
             cap="18 ?! Mais… t'as révisé QUAND toi ?"),
        dict(who="EMMA", say="J'ai pas révisé, papa. J'ai joué.",
             cap="J'ai pas révisé papa. J'ai joué 😏", gap=0.35),
    ]),
    dict(id="s10_nuit", pre=1.0, post=1.1, sfx=[("ding", -0.9), ("pop", -0.7)], lines=[
        dict(who="PAPA", say="Allez... encore une question, et après je dors.",
             cap="Allez… encore UNE question et après je dors 🤓"),
    ]),
    dict(id="s11_fin", pre=0.4, post=1.6, sfx=[("whoosh", 0.0)], lines=[
        dict(who="LEA", say="Révizap. Révise en jouant !", cap="RéviZap. Révise en jouant !"),
    ]),
]


# ---------------------------------------------------------------- utils
def read_wav(path):
    with wave.open(path) as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
        ch = w.getnchannels()
        if ch > 1:
            data = data.reshape(-1, ch).mean(axis=1)
        return data


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


KOKORO = None


def kokoro_style(spec):
    """spec = "ff_siwis" ou {"ff_siwis": 0.4, "am_michael": 0.6} (mélange de timbres)."""
    if isinstance(spec, str):
        return KOKORO.get_voice_style(spec)
    tot = sum(spec.values())
    return sum(KOKORO.get_voice_style(n) * (w / tot) for n, w in spec.items())


def tts_kokoro(v, text, raw):
    # voix neuronale Kokoro-82M (hors ligne) ; seule ff_siwis est native française,
    # les autres timbres sont des mélanges avec elle (accent quasi nul, timbre différent)
    global KOKORO
    if KOKORO is None:
        from kokoro_onnx import Kokoro
        KOKORO = Kokoro(os.path.join(HERE, "tts", "kokoro-quantized.onnx"), os.path.join(HERE, "tts", "voices.npz"))
    sig, sr = KOKORO.create(text, voice=kokoro_style(v.get("voice", "ff_siwis")),
                            speed=v.get("speed", 0.95), lang="fr-fr")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())


def tts(who, text, out):
    raw = out + ".raw.wav"
    v = VOICES[who]
    if v["engine"] == "kokoro":
        tts_kokoro(v, text, raw)
        semi = v.get("pitch", 0)  # hauteur en demi-tons, sans changer la vitesse
        filt = (f"rubberband=pitch={2 ** (semi / 12):.4f}:formant=preserved," if semi else "") + \
            "aresample=44100,highpass=f=70"
        if v.get("fx") == "radio":  # effet télé/téléphone léger, qui reste compréhensible
            filt += ",highpass=f=220,lowpass=f=5000,acompressor=threshold=-18dB:ratio=3"
        filt += ",loudnorm=I=-18:TP=-2:LRA=7"
        run(["ffmpeg", "-y", "-i", raw, "-af", filt + ",silenceremove=start_periods=1:start_threshold=-45dB,"
             "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", str(SR), out])
        os.remove(raw)
        return read_wav(out)
    if v["engine"] in ("fr1", "fr4"):
        # voix MBROLA (fr1 = homme, fr4 = femme) ; k = transposition, tempo = vitesse
        run(["espeak-ng", "-v", "mb-" + v["engine"], "-s", str(v.get("speed", 160)), "-p", str(v.get("pitch", 50)), "-w", raw, text])
        k, tempo = v.get("k", 1.0), v.get("tempo", 1.0)
        filt = f"asetrate={int(16000 * k)},aresample=44100,atempo={tempo / k:.4f},highpass=f=70,lowpass=f=7500,volume=1.6"
    else:
        run(["pico2wave", "-l", "fr-FR", "-w", raw, text])
        k, tempo = v.get("k", 1.0), v.get("tempo", 1.0)
        filt = f"asetrate={int(16000 * k)},aresample=44100,atempo={tempo / k:.4f},highpass=f=90,volume=1.25"
    if v.get("fx") == "radio":
        filt += ",highpass=f=300,lowpass=f=3400"
    run(["ffmpeg", "-y", "-i", raw, "-af", filt + ",silenceremove=start_periods=1:start_threshold=-45dB,"
         "areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ac", "1", "-ar", str(SR), out])
    os.remove(raw)
    return read_wav(out)


# ---------------------------------------------------------------- sfx synth
def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def tone(f, dur, d=0.25, a=0.004):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, a, d)


def noise(dur):
    return rng.standard_normal(int(dur * SR)).astype(np.float32)


def lowpass(x, alpha):
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        y[i] = acc
    return y


def msum(*xs):
    out = np.zeros(max(len(x) for x in xs), dtype=np.float32)
    for x in xs:
        out[: len(x)] += x
    return out


def sfx(name):
    if name == "ding":
        return msum(0.35 * tone(1318.5, 0.7, 0.18), 0.21 * tone(1975.5, 0.7, 0.12),
                    0.3 * np.pad(tone(1760, 0.6, 0.2), (int(0.08 * SR), 0)))
    if name == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 300 + 1400 * t / 0.12
        return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.03)
    if name == "whoosh":
        n = noise(0.55)
        e = np.sin(np.linspace(0, np.pi, len(n))) ** 2
        return 0.35 * lowpass(n, 0.08) * e * 3
    if name == "door":
        thump = tone(62, 0.5, 0.09, 0.001) + 0.6 * tone(110, 0.5, 0.05, 0.001)
        clack = lowpass(noise(0.08), 0.5) * env(int(0.08 * SR), 0.001, 0.015)
        return msum(0.8 * thump, 0.5 * clack)
    if name == "books":
        out = np.zeros(int(1.3 * SR), dtype=np.float32)
        for k in range(9):
            st = int((0.05 + k * 0.11 + rng.uniform(0, 0.05)) * SR)
            th = 0.5 * tone(rng.uniform(80, 150), 0.25, 0.05, 0.001) + \
                0.3 * lowpass(noise(0.25), 0.3) * env(int(0.25 * SR), 0.001, 0.03)
            out[st:st + len(th)] += th[: len(out) - st] * rng.uniform(0.5, 1)
        return out
    if name == "typing":
        out = np.zeros(int(1.4 * SR), dtype=np.float32)
        for k in range(10):
            st = int((k * 0.13 + rng.uniform(0, 0.04)) * SR)
            c = 0.25 * noise(0.02) * env(int(0.02 * SR), 0.0005, 0.004)
            out[st:st + len(c)] += c
        return out
    if name == "send":
        n = int(0.3 * SR)
        t = np.arange(n) / SR
        f = 500 + 2200 * (t / 0.3) ** 2
        return 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.12)
    if name == "shutter":
        a = 0.5 * lowpass(noise(0.05), 0.6) * env(int(0.05 * SR), 0.0005, 0.01)
        return np.concatenate([a, np.zeros(int(0.06 * SR)), a * 0.8])
    if name == "stamp":
        return msum(0.9 * tone(55, 0.6, 0.12, 0.001),
                    0.3 * lowpass(noise(0.1), 0.4) * env(int(0.1 * SR), 0.001, 0.02))
    if name == "tick":
        return 0.4 * lowpass(noise(0.03), 0.8) * env(int(0.03 * SR), 0.0003, 0.004) + 0 * tone(1, 0.03)
    if name == "boom":
        n = int(1.2 * SR)
        t = np.arange(n) / SR
        f = 90 * np.exp(-t * 3) + 35
        return msum(0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.35),
                    0.4 * lowpass(noise(0.6), 0.15) * env(int(0.6 * SR), 0.002, 0.15))
    if name == "scratch":
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        f = 900 * np.abs(np.sin(2 * np.pi * 3.5 * t)) + 150
        return 0.3 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.005, 0.25) * 0.6
    if name == "heart":
        b = tone(55, 0.18, 0.05, 0.002)
        return msum(0.8 * b, 0.6 * np.pad(b, (int(0.22 * SR), 0)))
    if name == "sneeze":
        a = lowpass(noise(0.25), 0.3) * np.linspace(0, 1, int(0.25 * SR)) ** 2 * 0.3
        b = lowpass(noise(0.35), 0.6) * env(int(0.35 * SR), 0.002, 0.08) * 0.8
        return np.concatenate([a, b])
    if name == "cash":
        return msum(0.3 * tone(2093, 0.8, 0.25), 0.3 * np.pad(tone(2637, 0.7, 0.25), (int(0.1 * SR), 0)))
    if name == "glitch":
        out = np.zeros(int(0.4 * SR), dtype=np.float32)
        for k in range(6):
            st = int(k * 0.06 * SR)
            c = 0.3 * np.sign(np.sin(np.arange(int(0.04 * SR)) * (0.1 + 0.08 * k)))
            out[st:st + len(c)] += c
        return out
    if name == "bell":
        return msum(0.35 * tone(880, 1.5, 0.6), 0.2 * tone(1320, 1.5, 0.4), 0.1 * tone(2210, 1.2, 0.3))
    if name == "riser":
        n = int(1.0 * SR)
        t = np.arange(n) / SR
        f = 200 + 1200 * t ** 2
        return 0.15 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.linspace(0, 1, n) + 0.1 * lowpass(noise(1.0), 0.2) * np.linspace(0, 1, n)
    raise ValueError(name)


# ---------------------------------------------------------------- music
def pluck(freq, dur, bright=0.5):
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    out = np.empty(n, dtype=np.float32)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.994 + 0.004 * bright)
    return out


def music(total, style="pop"):
    if style == "none":
        return np.zeros(int(total * SR), dtype=np.float32)
    if style == "dark":
        return music_dark(total)
    if style == "dance":
        return music_dance(total)
    bpm = 108
    beat = 60 / bpm
    n = int(total * SR) + SR
    out = np.zeros(n, dtype=np.float32)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]  # C Am F G
    bass = [36, 33, 29, 31]
    cache = {}

    def add(sig, t, g):
        st = int(t * SR)
        if st >= n:
            return
        seg = sig[: n - st]
        out[st:st + len(seg)] += g * seg

    t, bar = 0.0, 0
    while t < total:
        ch = prog[bar % 4]
        for b in range(4):
            tb = t + b * beat
            # kick + clap
            add(tone(58, 0.3, 0.07, 0.001), tb if b in (0, 2) else 10 ** 9, 0.55)
            if b in (1, 3):
                add(lowpass(noise(0.15), 0.6) * env(int(0.15 * SR), 0.001, 0.04), tb, 0.22)
            # hi-hat croches
            for h in (0, 0.5):
                add(noise(0.04) * env(int(0.04 * SR), 0.0005, 0.008), tb + h * beat, 0.07)
            # basse
            key = ("b", bass[bar % 4])
            if key not in cache:
                cache[key] = pluck(midi(bass[bar % 4]), beat * 0.95, 0.2)
            add(cache[key], tb, 0.38)
            # arpège ukulélé
            for k, s in enumerate((0, 0.5)):
                m = ch[(b * 2 + k) % 3] + (12 if (b + k) % 3 == 0 else 0)
                key = ("p", m)
                if key not in cache:
                    cache[key] = pluck(midi(m), beat * 1.2, 0.8)
                add(cache[key], tb + s * beat, 0.2)
        t += 4 * beat
        bar += 1
    return out[: int(total * SR)]


def music_dark(total):
    """Nappe mineure lente + piano feutré + battement grave (vidéos « psycho »)."""
    n = int(total * SR) + SR
    out = np.zeros(n, dtype=np.float32)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    bar = 60 / 72 * 4
    t, b = 0.0, 0
    while t < total:
        ch = prog[b % 4]
        m = int(bar * SR)
        tt = np.arange(m) / SR
        envp = np.minimum(1, tt / 1.2) * np.minimum(1, (bar - tt) / 1.2)
        pad = sum(np.sin(2 * np.pi * midi(x - 12) * tt) + 0.5 * np.sin(2 * np.pi * midi(x) * 1.003 * tt) for x in ch)
        st = int(t * SR)
        seg = (0.05 * pad * envp).astype(np.float32)
        out[st:st + len(seg)] += seg[: n - st]
        for k2, x in enumerate([ch[0] + 12, ch[2] + 12, ch[1] + 12, ch[2]]):
            p = pluck(midi(x), 1.6, 0.9) * 0.12
            s2 = st + int(k2 * bar / 4 * SR)
            out[s2:s2 + len(p)] += p[: max(0, n - s2)]
        t += bar
        b += 1
    return out[: int(total * SR)]


def music_dance(total):
    """Boucle dansante originale (4 temps, 124 bpm) : kick, clap, basse, accords."""
    bpm = 124
    beat = 60 / bpm
    n = int(total * SR) + SR
    out = np.zeros(n, dtype=np.float32)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[62, 65, 69], [58, 62, 65], [60, 64, 67], [57, 61, 64]]  # Dm Bb C A
    bass = [38, 34, 36, 33]
    t, bar = 0.0, 0
    cache = {}
    while t < total:
        for b in range(4):
            tb = t + b * beat
            st = int(tb * SR)
            for sig, g in ((tone(55, 0.25, 0.06, 0.001), 0.6),):
                out[st:st + len(sig)] += g * sig[: max(0, n - st)]
            if b in (1, 3):
                c = lowpass(noise(0.12), 0.7) * env(int(0.12 * SR), 0.001, 0.03) * 0.25
                out[st:st + len(c)] += c[: max(0, n - st)]
            for h in (0.5,):
                s2 = int((tb + h * beat) * SR)
                hh = noise(0.05) * env(int(0.05 * SR), 0.0005, 0.01) * 0.1
                out[s2:s2 + len(hh)] += hh[: max(0, n - s2)]
                key = ("b", bass[bar % 4])
                if key not in cache:
                    cache[key] = pluck(midi(bass[bar % 4]), beat * 0.45, 0.3)
                bs = cache[key] * 0.45
                out[s2:s2 + len(bs)] += bs[: max(0, n - s2)]
            if b % 2 == 0:
                for x in prog[bar % 4]:
                    key = ("c", x)
                    if key not in cache:
                        cache[key] = pluck(midi(x), beat * 0.3, 0.95)
                    c2 = cache[key] * 0.12
                    s3 = int((tb + 0.75 * beat) * SR)
                    out[s3:s3 + len(c2)] += c2[: max(0, n - s3)]
        t += 4 * beat
        bar += 1
    return out[: int(total * SR)]


# ---------------------------------------------------------------- build
def main():
    global SCENES, BUILD, VOX, MUSIC, VOICES
    import sys
    if len(sys.argv) > 1:
        spec = json.load(open(sys.argv[1]))
        vid = os.path.splitext(os.path.basename(sys.argv[1]))[0]
        BUILD = os.path.join(HERE, "build", vid)
        SCENES, MUSIC = spec["scenes"], spec.get("music", "pop")
        VOICES = spec["voices"]
    VOX = os.path.join(BUILD, "voix")
    os.makedirs(VOX, exist_ok=True)
    timeline = dict(scenes=[], lines=[], sfx=[])
    voice = []  # (start, signal)
    t = 0.0
    li = 0
    for sc in SCENES:
        start = t
        cur = start + max(PRE_MIN, sc.get("pre", 0))
        for j, ln in enumerate(sc["lines"]):
            cur += max(GAP_MIN, ln.get("gap", 0)) if j else ln.get("gap", 0)
            path = os.path.join(VOX, f"{li:02d}_{ln['who'].lower()}.wav")
            sig = tts(ln["who"], ln["say"], path)
            d = len(sig) / SR
            voice.append((cur, sig))
            hop = SR // 30  # enveloppe à 30 i/s pour la synchro labiale
            rms = [float(np.sqrt(np.mean(sig[k:k + hop] ** 2))) for k in range(0, len(sig), hop)]
            peak = max(rms) or 1
            timeline["lines"].append(dict(who=ln["who"], cap=ln["cap"], start=round(cur, 3),
                                          dur=round(d, 3), scene=sc["id"],
                                          env=[round(min(1, r / peak * 1.3), 2) for r in rms]))
            if ln.get("sfx"):
                timeline["sfx"].append(dict(name=ln["sfx"], t=round(cur, 3)))
            if ln.get("nocap"):
                timeline["lines"][-1]["nocap"] = True
            cur += d
            li += 1
        end = max(cur + max(POST_MIN, sc.get("post", 0)), start + sc.get("min", 0))
        for name, off in sc.get("sfx", []):
            timeline["sfx"].append(dict(name=name, t=round(start + off if off >= 0 else end + off, 3)))
        timeline["scenes"].append(dict(id=sc["id"], start=round(start, 3), dur=round(end - start, 3),
                                       music=sc.get("music", 1.0)))
        t = end
    total = t
    timeline["total"] = round(total, 3)

    n = int(total * SR) + SR
    vtrack = np.zeros(n, dtype=np.float32)
    for st, sig in voice:
        i = int(st * SR)
        vtrack[i:i + len(sig)] += sig
    ftrack = np.zeros(n, dtype=np.float32)
    for s in timeline["sfx"]:
        sig = sfx(s["name"]).astype(np.float32)
        i = int(s["t"] * SR)
        ftrack[i:i + len(sig)] += sig[: n - i]

    mus = np.zeros(n, dtype=np.float32)
    m = music(total, MUSIC)
    mus[: len(m)] = m
    # ducking : la musique baisse quand quelqu'un parle
    act = np.convolve(np.abs(vtrack), np.ones(2205) / 2205, mode="same") > 0.01
    duck = np.where(act, 0.22, 1.0).astype(np.float32)
    duck = np.convolve(duck, np.ones(8820) / 8820, mode="same")
    # musique coupée net pendant la panique (effet comique) puis reprise
    gain = np.ones(n, dtype=np.float32)
    for sc in timeline["scenes"]:
        g = 0.25 if sc["id"] in ("s3_panique", "s4_sos") else sc.get("music", 1.0)
        a, b = int(sc["start"] * SR), int((sc["start"] + sc["dur"]) * SR)
        gain[a:b] = g
    duck *= np.convolve(gain, np.ones(4410) / 4410, mode="same")
    mix = 0.95 * vtrack + 0.55 * ftrack + 0.36 * mus * duck
    fade = int(1.2 * SR)
    end = int(total * SR)
    mix[end - fade:end] *= np.linspace(1, 0, fade)
    mix = mix[:end]
    mix /= max(1e-6, np.abs(mix).max()) / 0.92
    # volume final au standard des plateformes (TikTok/YouTube ≈ -14 LUFS)
    tmp = os.path.join(BUILD, "mix_raw.wav")
    write_wav(tmp, mix)
    run(["ffmpeg", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "1",
         os.path.join(BUILD, "soundtrack.wav")])
    os.remove(tmp)
    with open(os.path.join(BUILD, "timeline.json"), "w") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=1)
    print(f"durée totale : {total:.2f} s, {len(timeline['lines'])} répliques")


if __name__ == "__main__":
    main()
