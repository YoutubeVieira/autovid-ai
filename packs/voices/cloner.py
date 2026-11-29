"""Cloneur de voix intégré (kNN-VC, licence MIT, 100 % hors-ligne): une voix FRANÇAISE de base claire (Supertonic) est convertie vers le timbre
d'une voix de référence que TU possèdes (ou dont tu as l'accord écrit). Le texte et la diction restent ceux de la voix de base.

    python3 cloner.py script.txt --out voix/ --ref ma_voix.wav [autre.wav ...] --proprietaire "Prénom" --consent-oui [--nom-voix narrateur] [--base-speaker 9] [--topk 4] [--verify]

CONSENTEMENT (obligatoire): n'utilise que ta propre voix ou celle d'une personne qui a donné son accord (pour un mineur: accord du parent).
Jamais la voix d'une personne publique, d'un proche sans accord ou d'un tiers. Chaque clonage est enregistré dans voix_clonees/registre.json.
La vidéo doit être marquée « contenu généré par IA / voix synthétique ». Plus la référence est longue et propre (30 s à 5 min, sans musique ni bruit), meilleur est le résultat.
Installation: pip install torch torchaudio numpy soundfile ; poids téléchargés automatiquement depuis les releases GitHub de bshall/knn-vc (1,3 Go, une fois)."""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("script")
ap.add_argument("--out", required=True)
ap.add_argument("--ref", nargs="+", required=True, help="fichier(s) audio de la voix à reproduire (≥ 10 s, idéalement 30 s à 5 min)")
ap.add_argument("--proprietaire", required=True, help="nom de la personne dont c'est la voix")
ap.add_argument("--consent-oui", action="store_true", help="je confirme que cette voix est la mienne ou que j'ai l'accord de son propriétaire")
ap.add_argument("--nom-voix", default="voix_clonee")
ap.add_argument("--base-speaker", type=int, default=9, help="voix de base Supertonic (0-4 femmes, 5-9 hommes)")
ap.add_argument("--speed", type=float, default=1.05)
ap.add_argument("--topk", type=int, default=4, help="plus petit = plus proche de la référence, plus grand = diction plus stable")
ap.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
ap.add_argument("--verify", action="store_true", help="réécoute avec Whisper small et affiche les phrases à écouter")
a = ap.parse_args()

if not a.consent_oui:
    sys.exit("Refusé: ajoute --consent-oui seulement si cette voix est la tienne ou si son propriétaire t'a donné son accord.")
for f in a.ref:
    if not os.path.exists(f):
        sys.exit(f"Référence introuvable: {f}")
os.makedirs(a.out, exist_ok=True)

# 1) voix de base française (diction claire)
tmp = tempfile.mkdtemp()
base = os.path.join(tmp, "base")
cmd = [sys.executable, os.path.join(HERE, "tts.py"), a.script, "--out", base, "--engine", "supertonic", "--speaker", str(a.base_speaker), "--speed", str(a.speed)]
print("1/3 voix de base française")
subprocess.run(cmd, check=True)

# 2) conversion de timbre (kNN-VC)
sys.path.insert(0, os.path.join(HERE, "knnvc"))
import torch  # noqa: E402,F401
import torchaudio  # noqa: E402
import hubconf  # noqa: E402

print("2/3 conversion vers la voix de référence (", a.device, ")")
vc = hubconf.knn_vc(pretrained=True, prematched=True, device=a.device)
query = vc.get_features(os.path.join(base, "voice.wav"))
pool = vc.get_matching_set(list(a.ref))
if pool.shape[0] < 400:                                    # ~ 8 s de parole
    print("ATTENTION: référence très courte (< 10 s de parole): qualité limitée, donne 30 s ou plus.")
out_wav = vc.match(query, pool, topk=a.topk)
raw = os.path.join(tmp, "conv.wav")
torchaudio.save(raw, out_wav[None], 16000)

# 3) sortie: 44,1 kHz mono + cues identiques à la voix de base (même durée)
final = os.path.join(a.out, "voice.wav")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af", "highpass=f=70,alimiter=limit=0.95:level=disabled", final], check=True)
for f in ("voice.json", "voice.srt"):
    shutil.copy(os.path.join(base, f), os.path.join(a.out, f))
d = json.load(open(os.path.join(a.out, "voice.json"), encoding="utf-8"))
d["voice"] = f"Voix clonée (kNN-VC) de {a.proprietaire}, base française Supertonic n°{a.base_speaker}"
d["license"] = "kNN-VC (MIT) ; Supertonic (code MIT, modèle OpenRAIL-M, à reverifier) ; voix : accord de " + a.proprietaire
json.dump(d, open(os.path.join(a.out, "voice.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

# registre de consentement
reg_dir = os.path.join(HERE, "voix_clonees")
os.makedirs(reg_dir, exist_ok=True)
rp = os.path.join(reg_dir, "registre.json")
reg = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else []
reg.append({"nom_voix": a.nom_voix, "proprietaire": a.proprietaire, "consentement": True, "date": datetime.date.today().isoformat(),
            "references": [{"fichier": os.path.basename(f), "sha1": hashlib.sha1(open(f, "rb").read()).hexdigest()[:12]} for f in a.ref], "script": os.path.basename(a.script)})
json.dump(reg, open(rp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
shutil.rmtree(tmp, ignore_errors=True)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final]))
print(f"3/3 OK -> {final} ({dur:.1f} s). Voix synthétique: à signaler « contenu généré par IA ».")

if a.verify:
    m = os.path.join(HERE, "models", "sherpa-onnx-whisper-small")
    if os.path.isdir(m):
        subprocess.run([sys.executable, os.path.join(HERE, "verifier_phonetique.py"), a.script, a.out, "--asr-model", m])
    else:
        print("Modèle Whisper small absent: voir docs/A_TELECHARGER.md")
