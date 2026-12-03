#!/usr/bin/env python3
"""Contrôle des voix : transcrit chaque réplique avec Whisper et la compare au texte voulu.

Usage : python3 check_voices.py <build_dir> <script.json|-> [modele_whisper]
Affiche, par personnage : le taux de mots compris, le débit (mots/min) et les pires répliques.
"""
import json, os, re, subprocess, sys, unicodedata, glob
import numpy as np
from faster_whisper import WhisperModel

NUM = {"0": "zéro", "1": "un", "2": "deux", "3": "trois", "4": "quatre", "5": "cinq", "6": "six", "7": "sept",
       "8": "huit", "9": "neuf", "10": "dix", "18": "dix-huit", "20": "vingt", "100": "cent"}


def norm(t):
    t = t.lower().replace("’", "'").replace("8h", "huit heures")
    t = re.sub(r"\d+", lambda m: NUM.get(m.group(0), m.group(0)), t)
    t = unicodedata.normalize("NFD", t)
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", t.replace("'", " ").replace("-", " ")).split()


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[len(h)] / max(1, len(r)), len(r)


def load(f):
    out = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(out, np.float32)


def main():
    bdir, script = sys.argv[1], sys.argv[2]
    model = sys.argv[3] if len(sys.argv) > 3 else os.environ.get("WHISPER_MODEL")
    m = WhisperModel(model, device="cpu", compute_type="int8")
    tl = json.load(open(os.path.join(bdir, "timeline.json")))
    lines = []
    if script != "-":
        for sc in json.load(open(script))["scenes"]:
            lines += sc["lines"]
    files = sorted(glob.glob(os.path.join(bdir, "voix", "*.wav")))
    stats = {}
    for i, f in enumerate(files):
        say = lines[i]["say"] if i < len(lines) else tl["lines"][i].get("cap", "")
        who = tl["lines"][i]["who"]
        a = load(f)
        segs, _ = m.transcribe(a, language="fr", beam_size=5, condition_on_previous_text=False)
        hyp = " ".join(s.text for s in segs).strip()
        e, n = wer(say, hyp)
        st = stats.setdefault(who, {"err": 0, "n": 0, "sec": 0, "bad": []})
        st["err"] += e * n; st["n"] += n; st["sec"] += len(a) / 16000
        st["bad"].append((e, say, hyp))
    tot_e = sum(s["err"] for s in stats.values()); tot_n = sum(s["n"] for s in stats.values())
    print(f"TOTAL compris {100 * (1 - tot_e / max(1, tot_n)):.0f}%")
    for who, s in stats.items():
        print(f"  {who:10s} compris {100 * (1 - s['err'] / max(1, s['n'])):5.0f}%  débit {60 * s['n'] / max(.1, s['sec']):4.0f} mots/min")
        for e, say, hyp in sorted(s["bad"], reverse=True)[:2]:
            if e > 0.15:
                print(f"     ✗ {e:.0%}  voulu : {say}\n            entendu : {hyp}")


if __name__ == "__main__":
    main()
