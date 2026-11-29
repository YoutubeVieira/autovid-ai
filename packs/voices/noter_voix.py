"""Note chaque voix du casting pour la série: intelligibilité (Whisper small sur 4 phrases de la série, dont les pièges: chiffres, habitants, prénoms),
vitesse de parole, hauteur moyenne et variation de hauteur (expressivité), licence. Les notes de « rôle » sont un jugement éditorial (pas une écoute)."""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "editor"))
from autoeditor import asr
M = os.path.join(HERE, "models", "sherpa-onnx-whisper-small")
PHRASES = ["Dans cette ville, tes commentaires deviennent des habitants.",
           "Mamie, cuisinière à Nantes. Robin, le T-rex singe, à Paris.",
           "Il en manque treize pour les quinze premiers conseillers.",
           "Invite dix amis, et écris ton prénom et ton métier."]
cast = json.load(open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "cast20.json"), encoding="utf-8"))["voices"]
def f0_stats(path):
    tmp16 = path + ".16.wav"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", tmp16], check=True)
    path = tmp16
    with wave.open(path) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    hop, n = int(sr * 0.02), int(sr * 0.04); f = []
    for i in range(0, len(x) - n, hop):
        s = x[i:i + n]
        if np.sqrt((s ** 2).mean()) < 0.02: continue
        s = s - s.mean(); ac = np.correlate(s, s, "full")[n - 1:]
        lo, hi = int(sr / 500), int(sr / 70)
        k = ac[lo:hi].argmax() + lo
        if ac[k] > 0.35 * ac[0]: f.append(sr / k)
    f = np.array(f)
    return (float(np.median(f)), float(f.std() / f.mean())) if len(f) > 20 else (0.0, 0.0)
res = []
for v in cast:
    d = tempfile.mkdtemp(); sc = os.path.join(d, "s.txt")
    open(sc, "w", encoding="utf-8").write("\n".join(("0.1" if i == 0 else "+0.3") + " | " + p for i, p in enumerate(PHRASES)) + "\n")
    subprocess.run([sys.executable, os.path.join(HERE, "tts.py"), sc, "--out", d, "--cast-file", os.path.basename(sys.argv[1]) if len(sys.argv) > 1 else "cast20.json", "--cast", str(v["id"])], capture_output=True)
    wavp = os.path.join(d, "voice.wav")
    if not os.path.exists(wavp):
        res.append(dict(id=v["id"], nom=v["nom"], groupe=v["groupe"], erreur="génération impossible")); continue
    cues = json.load(open(os.path.join(d, "voice.json"), encoding="utf-8"))["cues"]
    wers = []
    for c, p in zip(cues, PHRASES):
        heard = asr.transcribe(M, wavp, start=max(0, c["start"] - 0.1), end=c["end"] + 0.15)
        wers.append(asr.compare(p, heard)[0])
    words = sum(len(p.split()) for p in PHRASES); dur = cues[-1]["end"] - cues[0]["start"]
    f0, var = f0_stats(wavp)
    res.append(dict(id=v["id"], nom=v["nom"], groupe=v["groupe"], wer=round(float(np.mean(wers)), 2), mots_par_s=round(words / dur, 2), f0_hz=round(f0), variation=round(var, 2), licence=v.get("licence", "")))
    print(res[-1], flush=True)
json.dump(res, open(os.path.join(HERE, "notes_voix20.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
