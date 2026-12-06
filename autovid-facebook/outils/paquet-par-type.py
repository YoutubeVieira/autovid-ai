"""Regroupe un paquet de semaine par TYPE pour un téléchargement groupé.

Usage : python3 outils/paquet-par-type.py N [Prefixe]
Lit out/SEMAINE-N-A-PROGRAMMER/ (créé par paquet-semaine.py) et crée :
  out/PAR-TYPE-SEMAINE-N/<Prefixe>-S<N>-REELS/        (toutes les vidéos + LEGENDES-REELS.txt)
  out/PAR-TYPE-SEMAINE-N/<Prefixe>-S<N>-CARROUSELS/   (toutes les images + LEGENDES-CARROUSELS.txt)
  out/PAR-TYPE-SEMAINE-N/<Prefixe>-S<N>-STORIES/      (toutes les stories + TEXTES-STORIES.txt)
et un zip par dossier. Les fichiers sont préfixés par la date et l'heure de publication (tri = ordre du calendrier).
"""
import shutil, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
n = sys.argv[1]
pref = sys.argv[2] if len(sys.argv) > 2 else ROOT.name
src = ROOT / 'out' / f'SEMAINE-{n}-A-PROGRAMMER'
dst = ROOT / 'out' / f'PAR-TYPE-SEMAINE-{n}'
if dst.exists():
    shutil.rmtree(dst)
types = {'REELS': [], 'CARROUSELS': [], 'STORIES': []}
dossiers = {t: dst / f'{pref}-S{n}-{t}' for t in types}
for d in dossiers.values():
    d.mkdir(parents=True)


def lire(p):
    return p.read_text().strip() if p.exists() else ''


for jour in sorted(p for p in src.iterdir() if p.is_dir()):
    date = '-'.join(jour.name.split('-')[:4])          # 2026-12-06-DIM
    epingle = lire(jour / '4-commentaire-a-epingler.txt')
    for f in sorted(jour.iterdir()):
        nom = f.name
        if nom.startswith('1-carrousel-') and nom.endswith('.png'):
            shutil.copy(f, dossiers['CARROUSELS'] / f"{date}-{nom.replace('1-carrousel-', '')}")
        elif nom.startswith('2-reel-') and nom.endswith('.mp4'):
            shutil.copy(f, dossiers['REELS'] / f"{date}-{nom.replace('2-reel-', '')}")
        elif nom.startswith('3-story-') and nom.endswith('.png'):
            shutil.copy(f, dossiers['STORIES'] / f"{date}-{nom.replace('3-story-', '')}")
    entete = f"===== {jour.name} ====="
    types['CARROUSELS'].append(f"{entete}  (11h00)\n{lire(jour / '1-carrousel-legende.txt')}\n\n--- Commentaire à épingler ---\n{epingle}")
    types['REELS'].append(f"{entete}  (13h00)\n{lire(jour / '2-reel-legende.txt')}\n\n--- Commentaire à épingler ---\n{epingle}")
    st = lire(jour / '3-story-texte.txt') or lire(jour / '3-story-autocollant-sondage.txt')
    types['STORIES'].append(f"{entete}  (18h00)\n{st or '(sondage/question : voir l’image ; ajouter l’autocollant Sondage dans Meta)'}")

noms = {'REELS': 'LEGENDES-REELS.txt', 'CARROUSELS': 'LEGENDES-CARROUSELS.txt', 'STORIES': 'TEXTES-STORIES.txt'}
for t, blocs in types.items():
    (dossiers[t] / noms[t]).write_text('\n\n'.join(blocs) + '\n')
    z = dst / f'{dossiers[t].name}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:
        for f in sorted(dossiers[t].iterdir()):
            zf.write(f, f'{dossiers[t].name}/{f.name}')
    print(f'{z.relative_to(ROOT)} — {len(list(dossiers[t].iterdir()))} fichiers, {z.stat().st_size / 1e6:.1f} Mo')
