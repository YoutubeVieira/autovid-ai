# AutoVid Facebook — « 40g Protein Prep » (Reels US) — consignes communes aux agents

Ce fichier est lu par **Google Antigravity** (règles de l'espace de travail) et importé par **Claude Code** (`CLAUDE.md`). Toute règle ajoutée ici s'applique aux deux.

## Le produit
Une page Facebook pour le public **américain** : recettes **riches en protéines et peu caloriques** en meal prep (≥ 40 g de protéines, < 500 kcal, 15 min). Reels verticaux 1080×1920, 20–30 s ; photos et carrousels 1080×1350 ; Stories. Configuration : `config/page.json`. Stratégie vérifiée (ce que le Mode IA de Google a proposé, ce qui a été confirmé ou corrigé) : `docs/strategie-mode-ia.md`.

## Langue
- Tout ce qui est publié (textes à l'écran, voix, légende, commentaire, carrousel) est en **anglais américain**, mesures US (oz, cups, tbsp) avec les grammes.
- Les échanges avec l'utilisateur restent en français.

## Règles non négociables
1. **Chiffres vrais** : protéines et calories calculées par `outils/macros.py` (base USDA FoodData Central). À l'écran : `{macros}`. Jamais de macros recopiées d'une IA ou d'un autre site.
2. **Originalité (règle Meta 2026)** : ≥ 70 % de la durée filmée par l'utilisateur (plats, mains, cuisson) ; clip de banque (Pexels, Pixabay, Canva) ≤ 3 s, transformé, crédité, jamais réutilisé ; la voix apporte une information (astuce, raison), elle ne décrit pas seulement l'écran.
   - **Mode Canva** (choix de l'utilisateur, 4 décembre 2026, en connaissance du risque) : Reels faits de vidéos de la bibliothèque **Canva Pro**, textes originaux et voix IA **Chatterbox** (`"mode": "canva"`, plans `"type": "canva"` avec `"recherche"`). `verifier` signale le risque Meta sans bloquer ; la valeur ajoutée doit venir de la recette calculée, des astuces et de la voix ; le 1er commentaire précise « stock footage for illustration » ; voix déclarée IA. Montage final dans l'éditeur Canva par l'utilisateur (le connecteur Canva ne monte pas de vidéo).
3. **IA honnête** : images IA pour fonds, ambiance, bannière ; jamais pour montrer « le plat fini » d'une recette. Vidéo ou voix photoréaliste générée → étiquette IA à la publication.
4. **Affiliation** : « #ad » dans la légende si des liens affiliés sont donnés ; « (paid link) » à côté des liens ; phrase Amazon complète dans la section À propos de la page.
5. **Santé** : pas d'avant/après, pas de kilos promis, pas de conseil médical ; allergènes signalés.
6. **5 versions, toujours** : 5 accroches, 5 titres, 5 couvertures pour chaque Reel ; thème choisi sur preuves (veille) ; mot-clé vérifié sur Google et YouTube (`python3 outils/veille.py mots-cles "<mot-clé>" --rapide`).
7. **Jamais** : publier, programmer, booster, payer ou répondre à un commentaire sans l'accord explicite de l'utilisateur ; coller une clé dans la conversation ; committer les médias (`entrees/`), `.env`, `out/`, `veille/<date>/`.

## Outils
```
python3 outils/macros.py recettes/<slug>.json            # macros USDA, compare à l'annonce
python3 outils/macros.py chercher "<aliment>"            # identifiant USDA (fdcId)
python3 reel.py verifier reels/<slug>.json               # originalité, durées, zone sûre, macros, mentions
python3 reel.py still reels/<slug>.json --plan N --zones # image de contrôle
python3 reel.py render reels/<slug>.json [--preview]     # vidéo, couverture, légende, 1er commentaire
python3 reel.py canva reels/<slug>.json                  # mode Canva : fiche de montage, textes PNG, voix, légende
python3 outils/voix-chatterbox.py reels/<slug>.json      # voix off IA Chatterbox → entrees/<slug>/voix.mp3 (--tous)
python3 outils/veille.py themes --projet facebook        # 6 bots automatiques (Google + YouTube)
python3 outils/stock-videos.py "<recherche>" --liste     # Pexels / Pixabay (clés dans .env)
```
Clés dans `.env` (jamais dans le chat) : `USDA_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY` — modèle `outils/env.exemple`.

## Avant de dire qu'un Reel est prêt
1. `macros.py` sans ⚠ ; `reel.py verifier` → « ✓ Reel conforme » (aucun « À REMPLIR »).
2. Rendu complet regardé (4 images au moins) ; texte lisible, dans la zone sûre, aucun carré vide.
3. `out/<slug>/facebook/` : légende, 1er commentaire, crédits et IA.
4. Feu vert de l'agent `controleur-conformite`. La publication est faite par l'utilisateur.
