---
description: "Créer 5 miniatures virales (1280x720) à partir de la veille : concepts, fonds Flow, montage Canva Pro, export et contrôle en vignette"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Suis `.claude/agents/createur-miniature-virale.md`.
2. Veille : `python3 outils/veille.py miniatures "<mot-clé>" --n 20 --periode mois` et `python3 outils/veille.py mots-cles "<mot-clé>" --rapide`.
3. Écris les 5 concepts dans `entrees/<slug>/miniatures/concepts.md`.
4. Montage dans Canva Pro (serveur MCP Canva requis dans Antigravity ; sinon maquettes Pillow), export PNG, pages vides écartées, fichiers `v1..v5.png`.
5. Contrôle en 168×94 px, planche des 5 versions ; l'utilisateur choisit.
