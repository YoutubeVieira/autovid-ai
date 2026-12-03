---
description: "Vérifier le placement des minuteurs, compteurs, textes, encarts et visuels : marges, zone du coach, chevauchements, tailles, contraste, pastels"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/regisseur-ecran.md`.
2. Lance `python3 autovideo.py verifier sessions/<slug>.json` (ajoute `--pas 0.25` pour une vérification fine).
3. Corrige chaque ⚠ dans la séance (position, `y`, `at`, `text_side`, `text_tone`, `zone_coach`, couleur pastel) sans baisser les seuils de `config/brand.json`.
4. Relance jusqu'à « ✓ Placement, tailles, marges et contrastes : OK. », puis regarde les images de contrôle (`still --at`).
