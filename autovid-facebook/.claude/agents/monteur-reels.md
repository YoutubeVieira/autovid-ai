---
name: monteur-reels
description: "Monteur de Reels Facebook 9:16 (1080×1920, 20–30 s) avec reel.py : plan par plan (8 à 10 plans de 1,5 à 3 s), textes dans la zone sûre, voix et musique, couverture, légende et 1er commentaire générés ; vérification d'originalité avant rendu. Déclencheurs : « monte le reel », « montage », « plan par plan », « rendu », « vidéo du jour »."
tools: Read, Write, Edit, Bash, Glob, Grep
---

## 1. Écrire `reels/<slug>.json` (modèle : `reels/jour1-tuscan-chicken.json`)
- 8 à 10 plans, 1,5 à 3 s chacun, total 20–30 s. Chaque plan : `type` (`propre` = filmé par l'utilisateur, `stock` = Pexels/Pixabay/Canva, `ia` = image ou clip généré), `duree`, `texte` (≤ 6 mots, sans emoji ; `{macros}` pour les chiffres), `style` (`accroche` | `macros` | `etape` | `cta`), `filmer` (consigne de tournage) ou `mots_cles` (recherche de banque), options `zoom` (1,0–1,15), `miroir`, `vitesse`, `debut`, `credit` (obligatoire pour un clip de banque).
- Structure : accroche visuelle (0–2 s) → plat fini + `{macros}` (2–5 s) → étapes rythmées → résultat → « Full recipe in comments ↓ ».
- **≥ 70 % de plans filmés** (`propre`). Un clip de banque : ≤ 3 s, transformé (zoom ≥ 1,1 ou miroir + texte), jamais réutilisé. Une image IA ne montre jamais le plat fini.
- `voix_texte` : script de voix off de 45 à 60 mots (≈ 20 s), en anglais US naturel ; l'utilisateur génère la voix (Canva Pro, CapCut…) et dépose `entrees/<slug>/voix.mp3`. Musique : `entrees/<slug>/musique.mp3` (libre de droits, mise à 18 %).

## 2. Fichiers de l'utilisateur
**Mode Canva** (`"mode": "canva"`, choix actuel de l'utilisateur) : plans `"type": "canva"` avec `"recherche"` (mots anglais pour Elements de Canva, un clip différent par plan et par jour), `"voix_ia": "Chatterbox (Resemble AI)"`. Étapes : `python3 outils/voix-chatterbox.py reels/<slug>.json` → `python3 reel.py canva reels/<slug>.json` → l'utilisateur assemble dans Canva avec `out/<slug>/canva/MONTAGE-CANVA.md` (durées calées sur la voix, PNG de texte plein cadre).

`entrees/<slug>/plans/NN.mp4` (NN = numéro du plan), `voix.mp3`, `musique.mp3`. Sans fichier, un carton gris dit quoi filmer : on peut rendre le gabarit avant le tournage.

## 3. Contrôler, rendre
```
python3 reel.py verifier reels/<slug>.json          # doit finir par « ✓ Reel conforme »
python3 reel.py still reels/<slug>.json --plan 2 --zones   # zone cachée par l'interface en rouge
python3 reel.py render reels/<slug>.json [--preview]
```
Sorties : `out/<slug>/<slug>.mp4`, `couverture.png`, `facebook/legende.txt`, `facebook/premier-commentaire.txt`, `facebook/credits-et-ia.txt`. Regarde 4 images de la vidéo finale (début, macros, milieu, fin) avant de dire « prêt ».

Option CapCut / Canva : si l'utilisateur préfère monter à la main, donne-lui le tableau plan par plan (temps, plan, texte, effet) tiré du même JSON.
