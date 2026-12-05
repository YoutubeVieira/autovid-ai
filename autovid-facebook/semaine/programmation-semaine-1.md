# Programmation semaine 1 — 3 publications par jour (du dimanche 6 au samedi 12 décembre 2026)

Heures de New York (America/New_York ; Paris = +6 h). À programmer par vous dans **Meta Business Suite → Planificateur**.

| Heure NY | Heure Paris | Publication | Fichiers |
|---|---|---|---|
| 11:00 | 17:00 | Carrousel (5 images 1080×1350) | `carrousel-1…5.png` + `legende-carrousel.txt` |
| 13:00 | 19:00 | Reel (vidéo 9:16, voix off IA) | `out/final/<slug>.mp4` + `legende-reel.txt` |
| 18:00 | 00:00 | Story (1080×1920) | `story.png` + autocollant lien vers le Reel |

Dossier de chaque jour : `out/publications/<date>_<slug>/` (non committé).

## Commentaire épinglé (recette complète + SEO ≈150 mots + 35 hashtags)
Meta Business Suite **ne programme pas** les commentaires. Dès que le Reel (et le carrousel) est en ligne : coller `commentaire-epingle.txt` en commentaire de la Page → ⋯ → **Épingler**.

## Au moment de programmer le Reel
- Activer l'étiquette **« Informations sur l'IA »** (voix générée par IA).
- Liens Amazon : pas encore fournis → aucun lien ni #ad dans les textes. Quand vous aurez vos liens Associates, remplissez `liens` dans `reels/<slug>.json` puis relancez `python3 outils/publications.py` : #ad, « (paid link) » et la phrase Amazon s'ajoutent automatiquement.

## Calendrier

### Dimanche 6 décembre — Creamy Tuscan Chicken Meal Prep (45 g protéines, 425 kcal)
- 11:00 carrousel · 13:00 Reel `jour1-tuscan-chicken.mp4` · 18:00 Story « Creamy, cheesy, 45g protein. Would you prep this? »
- Dossier : `out/publications/2026-12-06_jour1-tuscan-chicken/`

### Lundi 7 décembre — Turkey Taco Bowl (No Rice) (47 g protéines, 475 kcal)
- 11:00 carrousel · 13:00 Reel `jour2-turkey-taco-bowl.mp4` · 18:00 Story « Taco night, made lighter: 47g protein, no rice. »
- Dossier : `out/publications/2026-12-07_jour2-turkey-taco-bowl/`

### Mardi 8 décembre — Lemon Garlic Shrimp & Cauliflower Rice (52 g protéines, 340 kcal)
- 11:00 carrousel · 13:00 Reel `jour3-garlic-shrimp-cauli-rice.mp4` · 18:00 Story « 52g protein under 350 calories? Yes, shrimp. »
- Dossier : `out/publications/2026-12-08_jour3-garlic-shrimp-cauli-rice/`

### Mercredi 9 décembre — 15-Minute Beef & Broccoli (50 g protéines, 465 kcal)
- 11:00 carrousel · 13:00 Reel `jour4-beef-broccoli.mp4` · 18:00 Story « Better than takeout in 15 min. 50g protein. »
- Dossier : `out/publications/2026-12-09_jour4-beef-broccoli/`

### Jeudi 10 décembre — Egg White Breakfast Burrito (48 g protéines, 460 kcal)
- 11:00 carrousel · 13:00 Reel `jour5-egg-white-burrito.mp4` · 18:00 Story « No time for breakfast? Make 5 on Sunday. »
- Dossier : `out/publications/2026-12-10_jour5-egg-white-burrito/`

### Vendredi 11 décembre — Greek Chicken Gyro Bowl (51 g protéines, 425 kcal)
- 11:00 carrousel · 13:00 Reel `jour6-greek-chicken-bowl.mp4` · 18:00 Story « Gyro flavor, half the calories. 51g protein. »
- Dossier : `out/publications/2026-12-11_jour6-greek-chicken-bowl/`

### Samedi 12 décembre — Honey Mustard Pork & Sweet Potato (48 g protéines, 450 kcal)
- 11:00 carrousel · 13:00 Reel `jour7-pork-sweet-potato.mp4` · 18:00 Story « The leanest cut nobody cooks: pork tenderloin. »
- Dossier : `out/publications/2026-12-12_jour7-pork-sweet-potato/`

Régénérer : `python3 outils/publications.py` (textes SEO et hashtags : `semaine/publications-semaine-1.json`).
