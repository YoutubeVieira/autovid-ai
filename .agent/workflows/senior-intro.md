---
description: "Monter l'intro d'une séance (peur → explication → solution) avec zooms, textes animés, encarts sourcés et anatomie, 5 versions"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Lis `docs/donnees-scientifiques.md` (seuls chiffres autorisés à l'écran) puis suis `.claude/agents/monteur-intro.md`.
2. Écris 5 intros différentes, fais choisir l'utilisateur, place la retenue dans le segment `intro` de `sessions/<slug>.json` (clés `zoom`, `textes`, `faits`, `anatomie`) et ajoute la clé `"sources"`.
3. Lance `python3 autovideo.py check sessions/<slug>.json` puis `python3 autovideo.py verifier sessions/<slug>.json` jusqu'à « ✓ … OK ».
4. Images de contrôle (`python3 autovideo.py still sessions/<slug>.json --at <s>`) à chaque étape, puis `render --preview --until 20`.
