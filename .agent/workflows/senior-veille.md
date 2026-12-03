---
description: "Veille virale avec les 30 bots : thèmes qui explosent, mots-clés Google/YouTube, 5 thèmes × 5 versions"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Lance les bots automatiques : `python outils/veille.py themes --projet senior` (ou `--projet tous`), puis lis `veille/<date>/themes-senior/themes.md`.
2. Pour chaque bot `"source": "web"` du projet « senior » dans `veille/bots.json` : fais sa `mission` avec ta recherche web (3 à 8 recherches, sources de première main) et écris `veille/<date>/bots/<id>.md` (signaux avec URL et date, 3 thèmes candidats, mots-clés, visuels remarqués). Suis `.claude/agents/bot-veille.md`.
3. Synthèse dans `veille/<date>/synthese-senior.md` en suivant `.claude/skills/veille/SKILL.md` : 5 thèmes viraux avec preuves, 5 versions par thème (angle, hook, titre ≤ 60 caractères, miniature, format, mot-clé).
4. Vérifie le mot-clé de chaque version : `python outils/veille.py mots-cles "<mot-clé>" --rapide` ; garde ceux proposés par Google ET YouTube.
5. Résume en 5 lignes et recommande la version à produire en premier. Jamais de chiffre inventé : chaque signal cite sa source et sa date.
