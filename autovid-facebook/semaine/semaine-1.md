# Semaine 1 — 7 Reels « 40g Protein Prep »

Généré à partir de `recettes/` et `reels/` (macros calculées avec USDA FoodData Central par `outils/macros.py`). Publication : 19:00 Paris / 13:00 New York, **par vous**.

## Les 7 recettes

| Jour | Reel | Protéines | Calories | Allergènes |
|---|---|---|---|---|
| Lundi | Creamy Tuscan Chicken Meal Prep | 45 g | 425 kcal | milk |
| Mardi | Turkey Taco Bowl (No Rice) | 47 g | 475 kcal | milk |
| Mercredi | Lemon Garlic Shrimp & Cauliflower Rice | 52 g | 340 kcal | shellfish, milk |
| Jeudi | 15-Minute Beef & Broccoli | 50 g | 465 kcal | soy, wheat |
| Vendredi | Egg White Breakfast Burrito | 48 g | 460 kcal | egg, milk, wheat |
| Samedi | Greek Chicken Gyro Bowl | 51 g | 425 kcal | milk |
| Dimanche | Honey Mustard Pork & Sweet Potato | 48 g | 450 kcal | mustard |

## Liste de courses (si vous cuisinez les recettes ; 1 portion de chaque)

| Ingrédient | Total | Jours |
|---|---|---|
| chicken breast, raw | 340 g | Lun, Sam |
| light cream cheese | 30 g | Lun |
| chicken broth | 30 g | Lun |
| fresh baby spinach | 30 g | Lun |
| grated parmesan | 15 g | Lun, Mer |
| cooked jasmine rice | 235 g | Lun, Jeu, Sam |
| olive oil spray | 5 g | Lun, Mar, Ven, Sam, Dim |
| 93% lean ground turkey, raw | 200 g | Mar |
| black beans, canned, rinsed | 80 g | Mar |
| chopped romaine | 70 g | Mar |
| red bell pepper, diced | 90 g | Mar, Ven |
| salsa | 90 g | Mar, Ven |
| reduced-fat Mexican cheese blend | 30 g | Mar, Ven |
| lime juice | 5 g | Mar |
| shrimp, peeled, raw | 225 g | Mer |
| cauliflower rice | 200 g | Mer |
| garlic, minced | 9 g | Mer, Jeu |
| lemon juice | 25 g | Mer, Sam |
| olive oil | 7 g | Mer, Jeu |
| top sirloin steak, raw, thin strips | 200 g | Jeu |
| broccoli florets | 150 g | Jeu |
| low-sodium soy sauce | 15 g | Jeu |
| honey | 10 g | Jeu, Dim |
| liquid egg whites | 250 g | Ven |
| turkey sausage, raw | 60 g | Ven |
| flour tortilla (8-inch) | 50 g | Ven |
| nonfat plain Greek yogurt | 80 g | Sam |
| cucumber, diced | 50 g | Sam |
| grape tomatoes | 60 g | Sam |
| red onion, sliced | 20 g | Sam |
| feta, crumbled | 15 g | Sam |
| pork tenderloin, raw | 200 g | Dim |
| sweet potato, baked | 150 g | Dim |
| green beans | 100 g | Dim |
| yellow mustard | 10 g | Dim |

Épices : voir chaque recette (paprika, ail en poudre, chili, cumin, origan, thym, aneth, gingembre).

## Vidéo : mode Canva (vidéos Canva Pro + voix Chatterbox)

Pas de tournage : pour chaque Reel, `python3 reel.py canva reels/<slug>.json` produit `out/<slug>/canva/MONTAGE-CANVA.md` (recherche Canva plan par plan, durées calées sur la voix, textes en PNG plein cadre) ; la voix vient de `python3 outils/voix-chatterbox.py --tous`. Assemblage et export MP4 dans l'éditeur Canva, par vous. Choisir un clip différent pour chaque plan et chaque jour.

## Avant publication (chaque jour)

1. Remplir les liens Amazon Associates.
2. `python3 reel.py verifier reels/<slug>.json` → « ✓ Reel conforme ».
3. `python3 reel.py canva reels/<slug>.json`, montage dans Canva, puis regarder la vidéo exportée.
4. À la publication : étiquette « AI info » pour la voix si Facebook la propose.
5. Feu vert de l'agent `controleur-conformite`, puis publication par vous.
