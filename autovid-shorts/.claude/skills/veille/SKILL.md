---
name: veille
description: "Veille virale avec 30 bots : trouve les thèmes qui explosent (YouTube, Google, TikTok, Reddit, Product Hunt, App Store…), vérifie les mots-clés sur Google et YouTube, analyse les miniatures qui marchent, et rend 5 thèmes × 5 versions. À utiliser avant toute création de contenu, et pour « tendances », « viral », « quoi publier », « idées de vidéos », « thématiques », « mots-clés », « miniatures qui marchent », « 5 versions »."
---

# /veille — 30 bots, 5 thèmes, 5 versions chacun

Les 30 bots sont définis dans `veille/bots.json` (10 par projet : `shorts`, `senior`, `apps`). Ses `regles` s'appliquent toujours. Projet par défaut : celui de ce dépôt ; « tous » si l'utilisateur le demande.

## 1. Bots automatiques (Google + YouTube) — une commande
```
python3 outils/veille.py themes --projet <shorts|senior|apps|tous>
```
→ `veille/<date>/themes-<projet>/themes.md` : vidéos les plus fortes en vues/jour (🔥 = ≥ 3× la médiane), mots qui portent les vues dans les titres, mots-clés tapés sur Google et YouTube.

## 2. Bots web — en parallèle
Pour chaque bot `"source": "web"` du projet, lance un agent `bot-veille` avec son `id` (tous dans le même message, pour qu'ils travaillent en même temps ; par lots de 5 si plus de 10). Chacun écrit `veille/<date>/bots/<id>.md` avec ses sources datées.

## 3. Synthèse — `veille/<date>/synthese-<projet>.md`
1. **5 thèmes viraux**, chacun avec ses preuves : vidéos 🔥 (lien, vues/jour), mot-clé proposé par Google ET YouTube, signal des bots web (source + date).
2. **5 versions par thème** (25 en tout), en tableau : angle · hook (formule différente de `.claude/skills/yt-script/formules.md`) · titre ≤ 60 caractères · concept de miniature · format et durée · mot-clé principal.
3. **Vérification Google** du mot-clé principal de chaque version : `python3 outils/veille.py mots-cles "<mot-clé>" --rapide` ; garder ceux proposés par Google ET YouTube, remplacer les autres.
4. **Miniatures** pour les 2 meilleurs thèmes : agent `analyste-miniatures`.
5. **Recommandation** : la version à produire en premier, et pourquoi (preuves).

## Règles
- Jamais de chiffre inventé : tout vient des fichiers de `veille/` ou d'une source citée avec sa date ; une estimation est écrite « estimé ».
- S'inspirer de la mécanique (sujet, angle, format, rythme), jamais copier le titre, la miniature ou la vidéo d'autrui.
- Fin : 5 lignes de résumé dans la conversation + le chemin de `synthese-<projet>.md`.
