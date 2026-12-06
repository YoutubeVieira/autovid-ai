#!/usr/bin/env python3
"""Voix off des Reels avec Chatterbox (synthèse vocale open source de Resemble AI, licence MIT).

  python outils/voix-chatterbox.py reels/<slug>.json            → entrees/<slug>/voix.mp3
  python outils/voix-chatterbox.py --tous                       → les 7 Reels de reels/
  options : --ref ma-voix.wav   (clonage : UNIQUEMENT votre propre voix, ou une voix dont vous avez l'accord écrit)
            --expressivite 0.5  (0,25 calme → 0,7 énergique)   --cfg 0.5 (plus bas = débit plus lent)
            --force             (refaire une voix existante)

Lit "voix_texte" dans le Reel. La voix est générée phrase par phrase, puis assemblée avec de courtes pauses.
Chaque fichier Chatterbox porte un filigrane audio imperceptible (Perth, Resemble AI) : c'est une voix IA,
à déclarer « AI info » sur Facebook si Meta le demande (voir docs/strategie-mode-ia.md).

Installation (une fois, sur le PC) : pip install chatterbox-tts
  — télécharge environ 3 Go (modèle sur huggingface.co) ; une carte graphique NVIDIA accélère beaucoup,
    sans elle compter 1 à 3 minutes par Reel.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAUSE = 0.22  # secondes entre deux phrases


def phrases(texte):
    morceaux = [m.strip() for m in re.split(r"(?<=[.!?])\s+", texte.strip()) if m.strip()]
    out = []
    for m in morceaux:  # Chatterbox est plus fiable sous ~250 caractères
        while len(m) > 250:
            coupe = m.rfind(",", 0, 250)
            coupe = coupe if coupe > 80 else 250
            out.append(m[:coupe + 1].strip())
            m = m[coupe + 1:].strip()
        out.append(m)
    return out


def duree(fichier):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(fichier)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reels", nargs="*")
    ap.add_argument("--tous", action="store_true")
    ap.add_argument("--ref", help="échantillon de VOTRE voix (wav/mp3, 10 s, sans musique)")
    ap.add_argument("--expressivite", type=float, default=0.5)
    ap.add_argument("--cfg", type=float, default=0.5)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    reels = sorted((ROOT / "reels").glob("*.json")) if a.tous else [Path(x) for x in a.reels]
    if not reels:
        sys.exit("Indiquez un Reel (reels/<slug>.json) ou --tous.")
    if not shutil.which("ffmpeg"):
        sys.exit("FFmpeg introuvable.")
    try:
        import torch
        import torchaudio
        from chatterbox.tts import ChatterboxTTS
    except ImportError:
        sys.exit("Chatterbox n'est pas installé : python -m pip install chatterbox-tts")
    device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
    print(f"Chargement de Chatterbox ({device})…")
    modele = ChatterboxTTS.from_pretrained(device=device)
    for chemin in reels:
        reel = json.loads(Path(chemin).read_text(encoding="utf-8"))
        texte = reel.get("voix_texte", "").strip()
        dest = ROOT / "entrees" / reel["slug"] / "voix.mp3"
        if not texte:
            print(f"– {reel['slug']} : pas de \"voix_texte\"")
            continue
        if dest.exists() and not a.force:
            print(f"= {reel['slug']} : voix déjà là ({dest.relative_to(ROOT)}), --force pour refaire")
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        torch.manual_seed(7)  # même texte → même voix d'un essai à l'autre
        morceaux = []
        for ph in phrases(texte):
            wav = modele.generate(ph, audio_prompt_path=a.ref, exaggeration=a.expressivite, cfg_weight=a.cfg)
            morceaux += [wav, torch.zeros(1, int(modele.sr * PAUSE))]
        with tempfile.TemporaryDirectory() as t:
            brut = Path(t) / "voix.wav"
            torchaudio.save(str(brut), torch.cat(morceaux[:-1], dim=1), modele.sr)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(brut), "-af", "loudnorm=I=-16:TP=-1.5",
                            "-ar", "44100", "-b:a", "192k", str(dest)], check=True)
        d = duree(dest)
        conseil = "" if 18 <= d <= 30 else "  ⚠ hors 18–30 s : raccourcir ou allonger \"voix_texte\""
        print(f"✔ {reel['slug']} : {dest.relative_to(ROOT)} ({d:.1f} s){conseil}")


if __name__ == "__main__":
    main()
