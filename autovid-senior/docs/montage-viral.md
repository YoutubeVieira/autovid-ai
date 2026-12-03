# Montage viral — règles chiffrées (seniors, anatomie 3D, vie quotidienne, sport)

Recherche du 3 décembre 2026, croisée avec nos propres mesures. **Il n'existe pas de chiffre officiel** de YouTube ou TikTok sur le rythme ou la taille du texte : les nombres ci-dessous sont des convergences entre guides de créateurs, recommandations d'accessibilité et nos analyses. Ce sont des points de départ, à vérifier avec `outils/analyser-video.py` et les statistiques réelles.

## 1. Combien de secondes par plan

| Moment | Durée d'un plan | D'où vient le chiffre |
|---|---|---|
| Hook (0–7 s) | **1 à 2 s**, premier changement avant 1,5 s | nos hooks testés (profil `hook`) ; guides Shorts : changer « toutes les 1 à 3 s » |
| Short / Reel (9:16) | **2 à 3 s** en moyenne, jamais > 6 s figé | nos mesures sur 2 vidéos virales : un changement visuel toutes les **2,2 s** et **3,1 s** ; guides : « toutes les 2–3 s » |
| Démonstration d'exercice senior (16:9, longue) | **un plan par exercice**, mais **un changement visuel toutes les 4 à 8 s** (texte qui apparaît, flèche, zoom doux, angle) | lisibilité pour 60–85 ans ; vidéos seniors en tête : plans longs de démonstration, coupes à chaque nouvel exercice |
| Anatomie 3D | **3 à 5 s** par mouvement montré, la zone musculaire ne s'allume **que pendant l'effort** (« muscle reveal ») | pratique des studios d'animation fitness |
| Vie quotidienne (B-roll : se lever d'une chaise, monter un escalier, porter des courses, jardiner) | **2 à 4 s** par plan, 2 ou 3 plans pour illustrer une phrase | même logique que le Short ; montre pourquoi l'exercice sert |

Règle d'or : **quelque chose change à l'écran au moins toutes les 3 s** dans un Short, **toutes les 8 s** dans une séance senior, sans jamais couper pendant un mouvement que le spectateur doit imiter.

## 2. Combien de texte

| Format | Texte à l'écran |
|---|---|
| Sous-titres (Short) | **2 à 6 mots** par bloc, ≤ 42 caractères par ligne, 1 à 2 lignes, mot clé mis en valeur (1 mot de couleur) |
| Consigne d'exercice (séance) | **une seule consigne**, ≤ 48 caractères (« Gently lift your knees ») |
| Titre / carte | **≤ 4 mots** (« BETTER BALANCE ») |
| Miniature | **≤ 4 mots**, différents du titre ; souvent un chiffre (« 10 MIN ») |
| Anatomie 3D | **1 étiquette** par muscle allumé (« Quadriceps »), 1 à 2 mots |

## 3. Quelle police

- **Sans-serif, épaisse** pour tout ce qui doit être lu vite : Montserrat SemiBold/Bold, Inter Medium/Bold, Poppins Bold, Arial Black (miniatures). Les recommandations d'accessibilité (Section 508) citent des sans-serif type Helvetica/Arial.
- **Chiffres en police à chasse fixe** pour un chronomètre stable (Roboto Mono) : il ne « tremble » pas.
- **Jamais de police manuscrite ou fine** pour une information ; manuscrite seulement pour un mot d'encouragement décoratif.
- Contraste fort : texte blanc ou jaune avec **contour noir** ou ombre (miniatures, Shorts) ; texte olive/blanc avec halo doux (séances seniors, notre charte).

## 4. Quelle taille (repère : hauteur de l'image)

| Élément | 9:16 (1080×1920) | 16:9 (1920×1080) |
|---|---|---|
| Sous-titre / consigne | **55–75 px** (≈ 3–4 % de la hauteur) | **44–56 px** (≈ 4–5 %) — public senior : rester en haut de la fourchette |
| Titre d'exercice | 70–90 px | 54–64 px |
| Chronomètre | — | 130–160 px |
| Texte de miniature | — | **≥ 12 % de la hauteur** (lisible en vignette de téléphone) |

Accessibilité : les guides de sous-titres retiennent **≥ 22 pt** par défaut (EU, université de Washington ≈ 29 px à l'écran) ; les seniors activent souvent les sous-titres et les agrandissent (AARP) → **publier aussi un fichier SRT** (fait par `autovideo.py`), plutôt que de tout incruster.

## 5. Où placer le texte

**9:16 (Shorts, Reels, TikTok)** — zones occupées par l'interface (pas de chiffre officiel ; on prend les plus prudents) :
- haut : **≈ 220 px** libres (nom du compte, statut) ;
- bas : **≈ 480 px** libres (légende, son, boutons) ;
- droite : **≈ 140 px** libres (j'aime, commentaire, partage) ;
- gauche : ≈ 60 px.
→ zone sûre ≈ **880 × 1220 px** au centre ; sous-titres dans le **tiers central**, légèrement au-dessus du milieu.

**16:9 (séances seniors)** :
- **corps complet toujours visible** (tête aux pieds) : pas de recadrage ni de zoom qui coupe le corps ;
- texte du côté **opposé au coach** (`text_side`), jamais sur le visage, les mains, les pieds ;
- consigne et chronomètre à **droite**, nom de la chaîne en haut à gauche, petit ;
- marge ≥ 70 px partout (notre `safe_margin`) ; rien dans les 15 % du bas pendant que YouTube affiche ses contrôles.

## 6. Anatomie 3D (comment c'est fait)
- Modèle 3D **riggé** (Blender) ou clips anatomiques avec **couche alpha** posés sur la vidéo du coach.
- **Muscles travaillés en couleur** (rouge = principal ; jaune = étiré, violet = secondaire selon les conventions d'apps de fitness), **le reste en gris**.
- La zone **s'allume pendant la phase d'effort**, puis s'éteint : le spectateur voit *quand* le muscle travaille.
- Une étiquette courte, une flèche de mouvement d'environ 1 s (déjà dans notre gabarit), et pas plus de 2 muscles à la fois.
- Sources de clips : marchés d'éléments 3D (licence à vérifier), studios sur devis, ou génération IA ; dans Canva, une image de muscle détouré peut servir d'incrustation fixe.

## 7. Senior × vie quotidienne × sport : la recette
1. **Hook (7 s)** : plan de vie quotidienne qui pose le problème (se relever d'une chaise, monter un escalier) → promesse chiffrée (« 10 minutes to better balance »).
2. **Pourquoi** (10–20 s) : 2 ou 3 plans de vie quotidienne + 1 plan anatomie 3D du muscle concerné.
3. **Séance** : coach plein écran, une consigne, chronomètre, flèche de mouvement ; changement visuel toutes les 4–8 s.
4. **Fin** : bénéfice dans la vie quotidienne (« Now try standing up without your hands »), appel à l'action doux.

Constats de nos bots (YouTube, décembre 2026) : en tête, **l'équilibre / la prévention des chutes** et **la marche à la maison** ; miniatures gagnantes = **vrais seniors en groupe sur chaise, bras levés, gros texte jaune ou blanc à contour noir, durée en chiffres**.

## Sources
- [Opus — sous-titres YouTube Shorts](https://www.opus.pro/blog/youtube-shorts-caption-subtitle-best-practices) · [Opus — longueur et format](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention) · [vidIQ — créer un Short](https://vidiq.com/blog/post/create-youtube-short-guide/) · [Descript — monter un format court](https://descript.com/blog/article/edit-short-form-video)
- Zones sûres : [Ignite Social Media](https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/) · [Revid](https://www.revid.ai/tiktok-safe-zone) · [AdaptlyPost](https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide) · [Remotion](https://www.remotion.dev/elements/overlays/social-safe-zones/)
- Accessibilité : [Section 508](https://section508.gov/create/captions-transcripts) · [UE, sous-titres](https://op.europa.eu/documents/d/accessibility/accessible-publishing-captions-requirements) · [AARP, sous-titres](https://www.aarp.org/personal-technology/tech-guru-streaming-subtitles/) · [Université de Washington](https://www.washington.edu/doit/node/4471)
- Rythme : [HubSpot](https://blog.hubspot.com/marketing/short-form-video-psychology) (≈ 4 s par plan en moyenne, citation d'experte) · [MarketingProfs / Vidyard](https://www.marketingprofs.com/charts/2023/49949/business-video-benchmarks-retention-rates-by-length) (taux de vidéos terminées selon la durée)
- Anatomie 3D : [CGTrader — modèle riggé, 43 exercices](https://www.cgtrader.com/3d-models/character/human-anatomy/muscle-anatomy-rigged-animated-43-exercise-highlights) · [Envato — muscles en surbrillance](https://elements.envato.com/dumbbell-squad-muscles-worked-anatomy-VSELPFP) · [Muscle & Motion](https://www.muscleandmotion.com/?p=15194) · [Payhip — muscle reveal](https://payhip.com/d3igital/blog/animations/muscle-reveal-animations)
