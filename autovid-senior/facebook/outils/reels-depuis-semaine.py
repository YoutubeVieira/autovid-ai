#!/usr/bin/env python3
"""Crée reels/<slug>.json pour chaque jour de semaine/exercices-semaine-<n>.json (format exercice senior).
   python3 outils/reels-depuis-semaine.py 1"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
n = sys.argv[1] if len(sys.argv) > 1 else '1'
sem = json.load(open(ROOT / 'semaine' / f'exercices-semaine-{n}.json'))
DUREES = [2.5, 4.0, 3.5, 3.5, 3.5, 3.5, 3.5, 3.5, 3.0]
for e in sem['jours']:
    textes = [e['accroche']] + e['court'] + [e['programme'].split(',')[0], 'Full guide in comments ↓']
    styles = ['accroche', 'muscles'] + ['etape'] * 6 + ['cta']
    r = {"slug": e['slug'], "type_contenu": "exercice", "titre": e['titre'], "mode": "auto",
         "voix_ia": "Chatterbox (Resemble AI)",
         "plans": [{"type": "stock", "duree": d, "style": s, "texte": t, "recherche": q}
                   for d, s, t, q in zip(DUREES, styles, textes, e['recherche'])],
         "voix_texte": e['voix'],
         "legende": f"{e['titre']}: {e['accroche'].rstrip('.')} 💚 Muscles worked, step by step, with a chair option. Full guide in the pinned comment 👇",
         "hashtags": ["#seniorfitness", "#chairexercise", "#over60", "#healthyaging", "#gentleexercise"], "liens": []}
    if e.get('recette'):
        r['recette'] = f"recettes/{e['recette']}.json"
    json.dump(r, open(ROOT / 'reels' / f"{e['slug']}.json", 'w'), indent=2, ensure_ascii=False)
    print('✔', e['slug'])
