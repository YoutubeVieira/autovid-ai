---
description: "Créer 5 hooks (intros) seniors avec des vidéos Pexels/Pixabay, les analyser et les améliorer jusqu'à 100/100"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/chasseur-hooks.md`.
2. Preuves : `python outils/veille.py youtube "<sujet>" --periode mois`, `mots-cles "<sujet>" --rapide`, `miniatures "<sujet>"`.
3. Vidéos libres : `python outils/stock-videos.py "<recherche en anglais>" --liste` puis `--choix N --vers stock/<theme>/<n>.mp4` (clés PEXELS_API_KEY et PIXABAY_API_KEY dans `.env`, à remplir par l'utilisateur).
4. Pour chacune des 5 versions : `python outils/monter-hook.py …` vers `entrees/hook-<theme>-vN/coach/01.mp4`, session `sessions/hook-<theme>-vN.json`, `python autovideo.py render … --preview`.
5. Analyse : `python outils/analyser-video.py out/<slug>/<slug>.mp4 --profil hook` ; corrige chaque critère ❌ et recommence jusqu'à 100/100.
6. Livre le tableau des 5 versions (promesse, formule, plans et crédits, score) et recommande la meilleure.
