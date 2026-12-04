---
name: veille
description: "Veille virale Facebook (10 bots, page 40g Protein Prep) : trouve les thèmes qui explosent (YouTube, Google, Reels concurrents, Google Trends, Reddit, Pinterest, Amazon US), vérifie les mots-clés sur Google et YouTube, analyse les couvertures de Reels qui marchent, et rend 5 thèmes × 5 versions. À utiliser avant toute création de contenu, et pour « tendances », « viral », « quoi publier », « idées de vidéos », « thématiques », « mots-clés », « couvertures qui marchent », « recettes virales », « 5 versions »."
---

# /veille — 10 bots Facebook, 5 thèmes, 5 versions chacun

Les 10 bots de ce projet (F01–F10) sont définis dans `veille/bots.json`. Ses `regles` s'appliquent toujours. Projet : `facebook`.

## 1. Bots automatiques (Google + YouTube) — une commande
```
python3 outils/veille.py themes --projet facebook
```
→ `veille/<date>/themes-<projet>/themes.md` : vidéos les plus fortes en vues/jour (🔥 = ≥ 3× la médiane), mots qui portent les vues dans les titres, mots-clés tapés sur Google et YouTube.

## 2. Bots web — en parallèle
Pour chaque bot `"source": "web"` du projet, lance un agent `bot-veille` avec son `id` (tous dans le même message, pour qu'ils travaillent en même temps ; par lots de 5 si plus de 10). Chacun écrit `veille/<date>/bots/<id>.md` avec ses sources datées.

## 3. Synthèse — `veille/<date>/synthese-<projet>.md`
1. **5 thèmes viraux**, chacun avec ses preuves : vidéos 🔥 (lien, vues/jour), mot-clé proposé par Google ET YouTube, signal des bots web (source + date).
2. **5 versions par thème** (25 en tout), en tableau : angle · accroche des 2 premières secondes (formule différente) · texte à l'écran ≤ 6 mots · couverture du Reel · durée 20–30 s · mot-clé principal.
3. **Vérification Google** du mot-clé principal de chaque version : `python3 outils/veille.py mots-cles "<mot-clé>" --rapide` ; garder ceux proposés par Google ET YouTube, remplacer les autres.
4. **Couvertures** pour les 2 meilleurs thèmes : agent `createur-couvertures`.
5. **Recommandation** : la version à produire en premier, et pourquoi (preuves).

## Règles
- Jamais de chiffre inventé : tout vient des fichiers de `veille/` ou d'une source citée avec sa date ; une estimation est écrite « estimé ».
- S'inspirer de la mécanique (sujet, angle, format, rythme), jamais copier le titre, la miniature ou la vidéo d'autrui.
- Fin : 5 lignes de résumé dans la conversation + le chemin de `synthese-<projet>.md`.
