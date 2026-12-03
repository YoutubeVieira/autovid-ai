---
description: "Analyser les miniatures qui marchent sur YouTube et Google (façon vidIQ) et proposer 5 concepts"
---

Travaille dans le dossier `autovid-senior/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. `python outils/veille.py miniatures "<mot-clé>" --n 20` (ajoute `--periode mois` pour les tendances récentes).
2. Ouvre `veille/<date>/miniatures-<mot-clé>/miniatures.md` et la planche `miniatures.jpg` ; note visage, texte, chiffres, couleurs du haut et du bas du classement.
3. Vérifie le motif avec une recherche web (Google Images, YouTube) sur le même mot-clé.
4. Écris `miniatures-reco.md` en suivant `.claude/agents/analyste-miniatures.md` : 5 règles appuyées sur les mesures, 5 concepts pour notre vidéo, ce qu'il faut éviter.
