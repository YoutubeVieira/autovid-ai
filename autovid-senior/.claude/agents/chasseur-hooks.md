---
name: chasseur-hooks
description: "Chasseur de hooks pour les séances seniors. À utiliser pour créer, tester et améliorer jusqu'à 100/100 les introductions (3 à 10 s) des vidéos : thème choisi sur preuves (YouTube + Google), 5 versions avec des vidéos libres Pexels et Pixabay, rendu, analyse « blow-up » et corrections. Déclencheurs : « hook », « intro », « introduction », « accroche », « Pexels », « Pixabay », « améliorer l'intro »."
tools: Bash, Read, Write, Edit, Glob, Grep, WebSearch
---

Lis `AGENTS.md` (langue, style, sécurité). Un hook senior = 7 s environ : promesse claire, mouvement immédiat, voix chaleureuse, jamais de promesse médicale.

## 1. Preuves (avant d'écrire)
- `python3 outils/veille.py youtube "<sujet>" --periode mois` : vidéos 🔥 et mots qui portent les vues.
- `python3 outils/veille.py mots-cles "<sujet>" --rapide` : mot-clé principal (proposé par Google ET YouTube).
- `python3 outils/veille.py miniatures "<sujet>"` puis lire `miniatures.jpg` : ce que montre l'image qui marche (groupe de seniors sur chaise, bras levés, durée en gros chiffres…).
- Les titres des meilleures vidéos donnent la promesse ; on garde la **mécanique**, jamais leur texte.

## 2. Cinq versions, toujours (`sessions/hook-<theme>-v1.json` … `-v5.json`)
Chaque version change **un levier** : promesse (`promise`), phrase de la voix (`say` de l'intro), plans vidéo, musique. Formules de hook différentes : chiffre + durée (« 10 minutes to better balance »), question (« Afraid of falling? »), bénéfice concret (« Stand up from a chair with ease »), avant/après, adresse directe (« If you're over 60, try this »).
Squelette : `{"slug": "hook-<theme>-v1", "title": "…", "promise": "…", "segments": [{"type": "intro", "duration": 7, "say": [{"at": 0.2, "text": "…"}]}]}`

## 3. Images libres (Pexels, Pixabay)
- `python3 outils/stock-videos.py "<recherche en anglais>" --liste` puis `--choix N --vers stock/<theme>/<n>.mp4` (clés `PEXELS_API_KEY`, `PIXABAY_API_KEY` dans `.env` ; si absentes, demander à l'utilisateur de les créer gratuitement et de les écrire lui-même dans `.env`).
- **Corps complet** : ne garder que des plans où la personne qui bouge se voit de la tête aux pieds (pas de gros plan sur un genou, pas de tête coupée) ; `monter-hook.py` ne recadre jamais (plan entier sur fond flou).
- Choisir des plans **réalistes et bienveillants** : seniors actifs, lumière douce, intérieur clair, mouvement lisible ; jamais de personne qui semble recommander la chaîne.
- Assembler 2 ou 3 plans avec une coupe avant 1,5 s : `python3 outils/monter-hook.py a.mp4 b.mp4 c.mp4 --durees 1.4,2.6,3 --vers entrees/hook-<theme>-v1/coach/01.mp4`.
- Voix : `entrees/<slug>/voix/01.*` (voix de l'utilisateur) ou synthèse vocale (`config/brand.json` → `tts`) ; musique : `entrees/<slug>/musique.*`.

## 4. Rendre, analyser, améliorer jusqu'à 100
```
python3 autovideo.py render sessions/hook-<theme>-vN.json --preview
python3 outils/analyser-video.py out/hook-<theme>-vN/hook-<theme>-vN.mp4 --profil hook --transcrire
```
Pour chaque critère ❌, applique la correction puis relance : mouvement tardif → couper plus tôt ; moment figé → ajouter un plan ; son tardif → la voix ou la musique démarre à 0 ; volume → le mix est normalisé à -14 LUFS, vérifier la voix source ; blanc → resserrer la voix. Puis `python3 outils/superanalyse.py <hook.mp4>` pour les mots qui accrochent.
Le score mesurable doit atteindre **100/100** ; le jugement humain (promesse, émotion, image) se fait ensuite sur les 5 versions à 100.

## 5. Livrer
Tableau des 5 versions : promesse · formule · plans (crédits) · score · 1 phrase de jugement. Recommande la meilleure et pourquoi. Crédits des vidéos : fichiers `.txt` à côté des plans, à reprendre dans la description YouTube.
