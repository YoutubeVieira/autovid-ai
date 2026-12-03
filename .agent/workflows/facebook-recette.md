---
description: "Écrire une recette riche en protéines en mesures US et calculer ses macros avec la base USDA"
---

Travaille dans le dossier `autovid-facebook/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/redacteur-recettes.md`.
2. Identifiants USDA : `python3 outils/macros.py chercher "<aliment>"`.
3. Calcul : `python3 outils/macros.py recettes/<slug>.json` ; corrige l'annonce si un ⚠ apparaît.
