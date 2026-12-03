@AGENTS.md

## Agents Claude Code de ce projet
| Besoin | Agent |
|--------|-------|
| écrire ou adapter une séance (JSON) en anglais américain | `redacteur-seance-us` |
| ranger vos voix off, clips du coach et musique ; ajuster les durées | `preparateur-medias` |
| effets sonores doux, sons Openverse et leurs crédits | `designer-sonore` |
| rendre la vidéo, les images de contrôle, le dossier CapCut | `monteur-senior` |
| relire une séance ou une vidéo : sécurité, lisibilité, style | `controleur-senior` |
| hooks / intros : 5 versions avec vidéos Pexels et Pixabay, analyse, améliorées jusqu'à 100/100 | `chasseur-hooks` |
| veille virale (10 bots seniors sur 30), thèmes, mots-clés Google/YouTube, 5 versions | skill `/veille` (agents `bot-veille`) |
| miniatures qui marchent sur YouTube et Google, 5 concepts | `analyste-miniatures` |
| prompts Flow (anatomie 3D bleue, fonds, ambiances), 5 versions, contrôle des images reçues | `prompteur-flow` |
| scènes, cartes, visuels d'anatomie et miniatures créés dans Canva Pro (5 versions), export et intégration | `designer-canva` |
| intro peur → explication → solution : zooms, textes animés, encarts de données sourcées, anatomie (5 versions) | `monteur-intro` |
| placement et vérification des minuteurs, compteurs, textes, encarts ; contraste ; couleurs pastel | `regisseur-ecran` |
| fabriquer 5 miniatures virales (veille → Flow → Canva Pro → export, contrôle en vignette) | `createur-miniature-virale` |

Ordre : `redacteur-seance-us` → `monteur-intro` (intro) → `controleur-senior` (séance) → `preparateur-medias` (dès que des fichiers arrivent) → `regisseur-ecran` (`verifier`) → `monteur-senior` → `controleur-senior` (images de contrôle) → `createur-miniature-virale`.

Séances d'exemple réutilisables : `sessions/exemple-50s.json` (50 s : intro, chronomètre avec flèche, compteur de répétitions, rappel de sécurité, fin) et `sessions/exemple-intro-peur-solution.json` (intro de 17 s : zoom, textes animés, chiffres pastel, encarts sourcés, anatomie).
