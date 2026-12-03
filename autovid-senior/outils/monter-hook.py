#!/usr/bin/env python3
"""Assemble 2 à 4 plans (vidéos libres Pexels/Pixabay) en un hook 16:9 avec des coupes rapides.

  python3 outils/monter-hook.py plan1.mp4 plan2.mp4 plan3.mp4 --durees 1.4,2.6,3 --vers entrees/hook-balance-v1/coach/01.mp4

Chaque plan est recadré en 1920×1080 (sans déformation), coupé à sa durée et enchaîné sans fondu : une coupe
avant 1,5 s fait bouger l'image tout de suite (critère « Mouvement immédiat » du profil hook). Sans son :
la voix et la musique sont ajoutées par autovideo.py.
"""
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plans", nargs="+")
    p.add_argument("--durees", required=True, help="durée de chaque plan en secondes, séparées par des virgules")
    p.add_argument("--debuts", help="instant de départ dans chaque plan (défaut 0)")
    p.add_argument("--vers", required=True)
    a = p.parse_args()
    durees = [float(x) for x in a.durees.split(",")]
    debuts = [float(x) for x in a.debuts.split(",")] if a.debuts else [0.0] * len(a.plans)
    if not (len(durees) == len(debuts) == len(a.plans)):
        sys.exit("Il faut autant de durées (et de débuts) que de plans.")
    entrees, filtres = [], []
    for i, (f, d, s) in enumerate(zip(a.plans, durees, debuts)):
        entrees += ["-ss", str(s), "-t", str(d), "-i", f]
        # Corps complet : le plan est posé entier sur une copie floutée de lui-même (jamais recadré).
        filtres.append(f"[{i}:v]split[f{i}][b{i}];[b{i}]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                       f"gblur=sigma=40,eq=brightness=-0.04[bb{i}];[f{i}]scale=1920:1080:force_original_aspect_ratio=decrease[ff{i}];"
                       f"[bb{i}][ff{i}]overlay=(W-w)/2:(H-h)/2,fps=30,setsar=1,"
                       f"format=yuv420p,trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
    filtres.append("".join(f"[v{i}]" for i in range(len(a.plans))) + f"concat=n={len(a.plans)}:v=1:a=0[out]")
    Path(a.vers).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entrees, "-filter_complex", ";".join(filtres), "-map", "[out]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-an", a.vers], check=True)
    # Crédits : concaténés depuis les .txt écrits par stock-videos.py à côté de chaque plan.
    credits = [Path(f).with_suffix(".txt").read_text(encoding="utf-8").strip() for f in a.plans if Path(f).with_suffix(".txt").exists()]
    if credits:
        Path(a.vers).with_suffix(".txt").write_text("\n".join(credits) + "\n", encoding="utf-8")
    print(f"✔ {a.vers}  ({sum(durees):.1f} s, coupes à " + ", ".join(f"{sum(durees[:i+1]):.1f} s" for i in range(len(durees) - 1)) + ")")


if __name__ == "__main__":
    main()
