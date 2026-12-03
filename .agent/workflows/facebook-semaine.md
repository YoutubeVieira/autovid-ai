---
description: "Préparer une semaine de contenu : veille, 7 recettes avec macros USDA, 7 Reels plan par plan, liste de tournage, 5 versions"
---

Travaille dans le dossier `autovid-facebook/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/directeur-page.md`.
2. Veille : `python3 outils/veille.py themes --projet facebook` puis les bots web F07–F10 de `veille/bots.json` avec ta recherche web (rapport `veille/<date>/bots/<id>.md`).
3. 7 recettes (`.claude/agents/redacteur-recettes.md`) : `python3 outils/macros.py recettes/<slug>.json` sans ⚠.
4. 7 Reels (`.claude/agents/monteur-reels.md`) : `python3 reel.py verifier reels/<slug>.json`.
5. Écris `plans/semaine-<date>.md` : planning, liste de courses, liste des plans à filmer, 5 accroches par Reel.
