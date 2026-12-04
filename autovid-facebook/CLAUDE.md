@AGENTS.md

## Agents Claude Code de ce projet
| Besoin | Agent |
|--------|-------|
| semaine de contenu (7 Reels + 7 photos/carrousels), stratégie, répartition du travail | `directeur-page` |
| recettes en mesures US, macros USDA, 5 titres | `redacteur-recettes` |
| Reel 9:16 plan par plan, rendu, couverture, légende et 1er commentaire générés | `monteur-reels` |
| « Mode IA » : prompts d'images (Flow, Canva IA, Midjourney…), 5 versions, étiquetage IA | `prompteur-ia` |
| carrousels, photos, Stories, bannière, guide PDF dans Canva Pro | `designer-canva` |
| 5 couvertures de Reel qui arrêtent le défilement | `createur-couvertures` |
| légende, 1er commentaire, Stories avec lien, Amazon US, réponses aux commentaires | `community-affiliation` |
| feu vert avant publication (originalité Meta, macros, mentions, IA, santé) | `controleur-conformite` |
| statistiques réelles, ce qu'on change la semaine suivante | `analyste-stats` |
| veille virale (10 bots F01–F10), 5 thèmes × 5 versions | skill `/veille` (agents `bot-veille`) |

Ordre : `/veille` → `directeur-page` → `redacteur-recettes` → `monteur-reels` (gabarit + liste de tournage) → tournage par l'utilisateur → `monteur-reels` (rendu) → `createur-couvertures` + `designer-canva` → `community-affiliation` → `controleur-conformite` → publication par l'utilisateur → `analyste-stats`.

Exemple complet : `recettes/jour1-tuscan-chicken.json` + `reels/jour1-tuscan-chicken.json` (9 plans, 21 s, 90 % filmé par vous, 45 g de protéines calculés).

Mode actuel : **Canva** (vidéos Canva Pro + textes originaux + voix Chatterbox) — `python3 outils/voix-chatterbox.py --tous` puis `python3 reel.py canva reels/<slug>.json`.

Semaine 1 prête (7 recettes calculées USDA, 7 gabarits de Reels vérifiés) : `semaine/semaine-1.md` — macros, liste de courses, liste de tournage plan par plan.
