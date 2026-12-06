#!/usr/bin/env python3
"""Rassemble une semaine dans un seul dossier à télécharger : out/SEMAINE-<n>-A-PROGRAMMER(.zip)
et écrit semaine/programmation-semaine-<n>.md.   python3 outils/paquet-semaine.py 2"""
import json, sys, shutil, datetime, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
n = sys.argv[1] if len(sys.argv) > 1 else '1'
f_ex = ROOT / 'semaine' / f'exercices-semaine-{n}.json'
sem = json.load(open(f_ex if f_ex.exists() else ROOT / 'semaine' / f'publications-semaine-{n}.json'))
EXO = f_ex.exists()
d0 = datetime.date.fromisoformat(sem['calendrier']['debut'])
JFR = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
AB = ['LUN', 'MAR', 'MER', 'JEU', 'VEN', 'SAM', 'DIM']
L = [f"# Programmation semaine {n} — 3 publications par jour ({JFR[d0.weekday()]} {d0.day} → {(d0 + datetime.timedelta(days=6)).day} {['', 'janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][d0.month]} {d0.year})", "",
     "Heures de New York (Paris = +6 h). À programmer dans **Meta Business Suite → Planificateur** (https://business.facebook.com/latest/planner).", "",
     "| Heure NY | Heure Paris | Publication | Fichiers |", "|---|---|---|---|",
     "| 11:00 | 17:00 | Carrousel (5 images) | `1-carrousel-11h00-1…5.png` + `1-carrousel-legende.txt` |",
     "| 13:00 | 19:00 | Reel (voix IA → activer « Informations sur l'IA ») | `2-reel-13h00-<slug>.mp4` + `2-reel-legende.txt` |",
     "| 18:00 | 00:00 (lendemain) | Story | `3-story-18h00.png` |", "",
     "**Commentaire épinglé** (`4-commentaire-a-epingler.txt`) : Meta ne programme pas les commentaires → le coller sous le Reel une fois en ligne, puis ⋯ → Épingler.", "",
     "## Calendrier", ""]
dest = ROOT / 'out' / f'SEMAINE-{n}-A-PROGRAMMER'
shutil.rmtree(dest, ignore_errors=True); dest.mkdir(parents=True)
for k, j in enumerate(sem['jours']):
    d = d0 + datetime.timedelta(days=k); slug = j['slug']
    if EXO:
        L += [f"### {JFR[d.weekday()].capitalize()} {d.day} — {j['titre']} (exercice)",
              f"- 11:00 carrousel muscles · 13:00 Reel · 18:00 Story {j['story'][0]} « {j['story'][1]} » → ajouter l'autocollant ({' / '.join(j['story'][2])})",
              f"- Dossier : `{d}-{AB[d.weekday()]}-{slug}/`", ""]
    else:
        r = json.load(open(ROOT / 'recettes' / f'{slug}.json')); m = r['annonce']
        L += [f"### {JFR[d.weekday()].capitalize()} {d.day} — {r['titre']} ({m['proteines']} g protéines, {m['calories']} kcal)",
              f"- 11:00 carrousel · 13:00 Reel · 18:00 Story « {j['story']} »", f"- Dossier : `{d}-{AB[d.weekday()]}-{slug}/`", ""]
    src = ROOT / 'out' / 'publications' / f'{d}_{slug}'; t = dest / f'{d}-{AB[d.weekday()]}-{slug}'; t.mkdir()
    for i in range(1, 6):
        shutil.copy(src / f'carrousel-{i}.png', t / f'1-carrousel-11h00-{i}.png')
    shutil.copy(src / 'legende-carrousel.txt', t / '1-carrousel-legende.txt')
    shutil.copy(ROOT / 'out' / 'final' / f'{slug}.mp4', t / f'2-reel-13h00-{slug}.mp4')
    shutil.copy(src / 'legende-reel.txt', t / '2-reel-legende.txt')
    shutil.copy(src / 'story.png', t / '3-story-18h00.png')
    shutil.copy(src / 'commentaire-epingle.txt', t / '4-commentaire-a-epingler.txt')
    if (src / 'story-texte.txt').exists() and EXO:
        shutil.copy(src / 'story-texte.txt', t / '3-story-autocollant-sondage.txt')
md = '\n'.join(L) + '\n'
(ROOT / 'semaine' / f'programmation-semaine-{n}.md').write_text(md); (dest / '00-PROGRAMMATION.md').write_text(md)
z = dest.with_suffix('.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:
    for f in sorted(dest.rglob('*')):
        zf.write(f, f.relative_to(dest.parent))
print(f'✔ {z.relative_to(ROOT)} ({z.stat().st_size / 1e6:.0f} Mo)')
