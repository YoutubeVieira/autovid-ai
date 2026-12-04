# Stratégie « 40g Protein Prep » — ce que dit le Mode IA de Google, vérifié

Source de départ : les réponses du **Mode IA de Google** fournies par l'utilisateur le 3 décembre 2026. Elles avertissent elles-mêmes : « Les réponses de l'IA peuvent contenir des erreurs ». Ce fichier sépare ce qui est **vérifié** (source officielle, date) de ce qui reste **à tester** sur la page. Mettre ce fichier à jour à chaque nouvelle vérification.

## 1. Le choix retenu
| Élément | Choix | Statut |
|---|---|---|
| Plateforme | Page Facebook dédiée (pas le profil perso), statut **Créateur** | conseil du Mode IA, raisonnable ; l'avantage « musiques » du statut Créateur n'est pas vérifié |
| Public | États-Unis, 25–55 ans, perte de poids sans frustration | hypothèse à confirmer par les statistiques de la page |
| Niche | **High-protein / low-calorie meal prep** | mot-clé « high protein meal prep » proposé par Google ET YouTube (veille du 03/12/2026) |
| Nom | **40g Protein Prep** (sinon Easy Protein Prep, Lean & Quick Kitchen, Macro Prep Kitchen) | vérifier la disponibilité sur Facebook |
| Catégories | Kitchen/Cooking, Health & Wellness Website, Food & Beverage | conseil du Mode IA |
| Monétisation | affiliation Amazon US (ustensiles), puis guide PDF de recettes, puis monétisation Meta si invitation | voir §3 |
| Vidéo (4 déc. 2026) | **Mode Canva** : clips de la bibliothèque Canva Pro + textes originaux + voix IA Chatterbox (open source, Resemble AI, filigrane audio Perth) ; montage dans l'éditeur Canva | **choix de l'utilisateur, risque accepté** : selon Meta (mars 2026), un assemblage de clips existants sans valeur ajoutée est « non original » → diffusion réduite, pas de monétisation. Atténuation : recette et macros propres, astuces dans la voix, textes originaux, 1er commentaire « stock footage for illustration », voix déclarée IA. À comparer avec 1 Reel filmé par semaine (tableau §6) |
| Rythme | 1 Reel/jour + 1 photo ou carrousel/jour, 19:00 Paris (13:00 New York) | hypothèse de départ, à ajuster avec les statistiques |

## 2. Corrections apportées au Mode IA
| Le Mode IA disait | En réalité | Conséquence dans le projet |
|---|---|---|
| « Creamy Tuscan Chicken : **48 g** de protéines, **435** kcal » | calcul USDA avec les mêmes quantités : **45,8 g** et **422 kcal** | jamais de macros recopiées : `outils/macros.py` (base USDA FoodData Central) ; « {macros} » dans les textes |
| Monter les 7 Reels de la semaine **entièrement** avec la bibliothèque vidéo Canva Pro / Pexels / Pixabay | Meta (mars 2026) : assembler des clips existants ou narrer ce qui est déjà à l'écran **sans valeur ajoutée** = contenu non original → moins diffusé, compte non recommandable, **démonétisé** | règle du projet : **≥ 70 % de plans filmés par vous**, clip de banque ≤ 3 s, jamais réutilisé (registre `donnees/stock-utilises.json`) ; `reel.py verifier` bloque sinon |
| Mettre « 85–90 % » de vidéo filmée soi-même | aucun chiffre officiel de Meta | on garde 70 % comme plancher interne, plus c'est haut mieux c'est |
| Reels de plus de 10 s pour les « bonus Meta » | non vérifié dans une source officielle ; Meta ne compte pas les vues de moins de 5 s | durée cible 20–30 s (contrôlée) |
| Liens affiliés en premier commentaire | pratique courante, effet sur la portée non documenté par Meta | à tester ; **la mention (#ad, « paid link ») est obligatoire** dans tous les cas |
| Hashtag « #affiliate » ou rien | Amazon renvoie aux règles FTC : mention claire à chaque lien (« #ad », « (paid link) », « #CommissionsEarned ») et phrase complète liée au compte (section À propos) | `reel.py` exige « #ad » si la vidéo a des liens ; « (paid link) » et la phrase Amazon sont ajoutés au 1er commentaire |

## 3. Règles vérifiées (à respecter)
- **Originalité Meta (mars 2026)** : contenus dupliqués, légèrement modifiés, réactions ou narrations sans apport, assemblages de clips → déclassés, puis compte non recommandable et démonétisé. La monétisation de contenu reste **sur invitation** (formulaire d'intérêt dans le tableau de bord professionnel) ; pas de seuil d'abonnés publié ; les vues répétées ou de moins de 5 s ne comptent pas. Sources : [Meta, mars 2026](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/), [Facebook for Creators](https://creators.facebook.com/blog/supporting-original-content-on-facebook).
- **Affiliation Amazon** : la phrase « As an Amazon Associate I earn from qualifying purchases » doit être associée au compte (section À propos), pas forcément répétée dans chaque post ; chaque lien porte une mention claire. Les publicités payantes / posts boostés avec liens Amazon sont signalés comme interdits par des guides tiers : **vérifier l'Operating Agreement avant de booster**. Source : [Amazon Associates — identification sur les réseaux sociaux](https://affiliate-program.amazon.com/help/node/topic/GHQNZAU6669EZS98).
- **IA (Meta)** : pas d'obligation d'étiqueter une **image fixe** générée par IA ; une **vidéo photoréaliste** ou un **son réaliste** créé ou modifié par IA peut devoir porter l'étiquette « AI info ». Meta détecte les métadonnées C2PA/IPTC des outils (Google, OpenAI, Adobe, Midjourney…). Source : [Meta — identifier les contenus IA](https://www.meta.com/en-gb/help/artificial-intelligence/1783222608822690/). Règle du projet : une image IA ne montre **jamais** « le plat fini » d'une recette (ce serait trompeur) ; voix IA = déclarer « AI info » si demandé.
- **Santé** : pas d'avant/après, pas de promesse de perte de poids chiffrée, pas de conseil médical ; on parle de recettes, de protéines et de calories calculées.

## 4. « Mode IA » dans ce projet : ce que l'IA fait, ce qu'elle ne fait pas
| L'IA fait | L'IA ne fait pas |
|---|---|
| veille (bots), idées, 5 versions de chaque accroche / titre / couverture | inventer des macros (→ USDA) ou des chiffres de vues |
| plan de tournage plan par plan, textes à l'écran, voix off, légende, 1er commentaire | remplacer le tournage : le plat, les mains, la cuisson sont **filmés** |
| prompts d'images (couverture, bannière, ambiance) pour Flow, Canva IA, Midjourney | montrer une image IA comme le plat de la recette |
| montage automatique (`reel.py`), vérifications, mise en page Canva | publier, programmer, booster ou dépenser sans l'accord de l'utilisateur |

## 5. Cadre administratif (France → États-Unis) — à faire valider
Le Mode IA cite le statut de micro-entrepreneur et le formulaire **W-8BEN** pour les plateformes américaines (convention fiscale franco-américaine). Ces points sont plausibles mais relèvent d'un conseil fiscal : les faire confirmer par l'URSSAF / impots.gouv.fr ou un comptable avant les premiers revenus.

## 6. Tableau de bord des tests (à remplir avec les vraies statistiques)
Après chaque semaine : vues à 3 s, durée moyenne de visionnage, taux de vidéos vues en entier, enregistrements, partages, clics sur les liens. Les décisions (horaire, durée, accroche) se prennent sur ces chiffres, pas sur les conseils généraux ci-dessus.
