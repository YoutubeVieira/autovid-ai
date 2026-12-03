---
description: "Monter un Reel 9:16 plan par plan avec reel.py, vérifier l'originalité et rendre la vidéo, la couverture, la légende et le 1er commentaire"
---

Travaille dans le dossier `autovid-facebook/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/monteur-reels.md`.
2. `python3 reel.py verifier reels/<slug>.json` jusqu'à « ✓ Reel conforme ».
3. `python3 reel.py still reels/<slug>.json --plan 2 --zones`, puis `python3 reel.py render reels/<slug>.json`.
4. Regarde 4 images de `out/<slug>/<slug>.mp4` avant de dire « prêt ».
