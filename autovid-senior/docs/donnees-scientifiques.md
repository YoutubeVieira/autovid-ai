# Données scientifiques et chiffres des États-Unis — à utiliser à l'écran

Vérifié le 3 décembre 2026. **Seuls les chiffres de ce fichier peuvent apparaître à l'écran sans nouvelle vérification.** Un chiffre absent d'ici : le chercher (WebSearch, source primaire : CDC, NIH, NCHS, Cochrane, revue à comité de lecture), l'ajouter ici avec le lien et la date, sinon écrire `[À VÉRIFIER]` et ne pas l'afficher.

Règles :
- Toujours la **source courte à l'écran** (« Source: CDC ») et la **source complète dans la description** (clé `"sources"` de la séance, recopiée automatiquement par `autovideo.py`).
- Pas d'arrondi qui change le sens : « 23% » reste 23 %, pas « un quart ».
- Une étude ≠ une promesse : « exercise programs cut falls by 23% *in studies* », jamais « this video prevents falls ».
- Peur sans panique (public de 60–85 ans) : un chiffre de peur, puis **la solution tout de suite**.

## 1. Le problème (la peur) — chutes aux États-Unis

| Chiffre (anglais, prêt à l'écran) | Détail | Source |
|---|---|---|
| **1 in 4** adults 65+ fall each year | ≈ 14 millions de personnes de 65 ans et plus déclarent une chute par an | [CDC — Older Adult Falls Data](https://www.cdc.gov/falls/data-research/facts-stats) |
| Falls are the **#1 cause of injury** for adults 65+ | première cause de blessure (et de décès par blessure) chez les 65 ans et plus | CDC, même page |
| **1 in 10** falls causes an injury that limits activity | soit ≈ 9 millions de chutes avec blessure par an | [CDC, MMWR 2023;72(35)](https://www.cdc.gov/mmwr/volumes/72/wr/mm7235a1.htm) |
| **Less than half** tell their doctor | moins de la moitié des personnes qui tombent en parlent à leur médecin | CDC |
| ≈ **$50 billion** a year | dépenses de santé liées aux chutes non mortelles des 65+ (États-Unis) | CDC |

## 2. Pourquoi (l'explication) — le muscle qui fond

| Chiffre | Détail | Source |
|---|---|---|
| **3–5% of muscle per decade** after 30 | perte musculaire liée à l'âge (sarcopénie) | [Harvard Health](https://www.health.harvard.edu/healthy-aging-and-longevity/a-guide-to-combatting-sarcopenia-and-preserving-muscle-mass-as-you-get-older) |
| up to **8% per decade** | fourchette haute, la perte s'accélère vers 60–65 ans et plus | [Cleveland Clinic](https://my.clevelandclinic.org/health/diseases/23167-sarcopenia) |
| **10–20%** of older adults | prévalence estimée de la sarcopénie (selon les critères) | [StatPearls / NCBI NBK560813](https://www.ncbi.nlm.nih.gov/books/NBK560813/) |
| Chair stand test | 5 levers de chaise en **plus de 15 s** = force des jambes faible (seuil clinique) | StatPearls, même page |

Anatomie à montrer (agent `prompteur-flow`) : **quadriceps et fessiers** (se lever d'une chaise), **mollets** (équilibre, pointe des pieds), **muscles du tronc** (stabilité). Une zone orange à la fois.

## 3. La solution — ce que disent les études

| Chiffre | Détail | Source |
|---|---|---|
| Exercise cuts the **rate of falls by 23%** | RR 0,77 (IC 95 % 0,71–0,83) ; 59 essais, 12 981 participants ; ≈ 195 chutes en moins pour 1 000 personnes | [Sherrington et al., Cochrane 2019, CD012424](https://pubmed.ncbi.nlm.nih.gov/30703272/) · [communiqué Cochrane](https://www.cochrane.org/news/new-cochrane-review-assesses-benefits-and-harms-exercise-preventing-falls-older-people-living) |
| **15% fewer people** fall | RR 0,85 ; 63 essais, 13 518 participants | même revue |
| Balance + functional exercises work best | les programmes d'équilibre et d'exercices fonctionnels sont les plus efficaces dans la revue | même revue |
| Otago program reduces **fear of falling** | méta-analyse 2024 (DMS 0,96) ; méta-analyse 2025 : 15 études, 1 278 participants | [PMC11177432](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11177432/) · [PMC12172654](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12172654/) |
| **150 min** a week + strength **2 days** + balance | recommandations officielles pour les 65+ | [CDC — Older adults activity](https://www.cdc.gov/physical-activity-basics/guidelines/older-adults.html) |
| Only **14%** of adults 65+ meet the guidelines | 13,9 % en 2022 (aérobie + renforcement) : 16,8 % (65–74), 12,3 % (75–84), 6,2 % (85+) | NCHS, rapporté par [Axios, 26/11/2024](https://www.axios.com/2024/11/26/seniors-federal-physical-activity-guidelines) |

⚠ **Non confirmé — ne pas afficher** : « Otago réduit les chutes de 35 % » (souvent cité, source primaire non retrouvée le 3/12/2026). Chiffre de prévalence de la peur de tomber : à chercher avant usage.

## 4. Gabarit d'intro « peur → explication → solution » (15–20 s)

| Temps | Contenu | Outil |
|---|---|---|
| 0–4 s | Question qui touche (« Afraid of falling? »), plan de vie quotidienne, zoom lent 1,0 → 1,1 | `textes` style `titre`, `zoom` |
| 4–8 s | Chiffre de peur en gros (« 1 IN 4 ») + encart sourcé | `textes` style `chiffre` (pastel pêche), `faits` |
| 8–11 s | Bonne nouvelle chiffrée (« −23% falls ») + encart sourcé | `chiffre` (pastel menthe), `faits` |
| 11–13,5 s | Anatomie : le muscle qui travaille | `anatomie` (côté opposé au coach) |
| 13,5–17 s | Promesse + consigne pratique (« Grab a sturdy chair ») | `textes` styles `ligne` et `petit` |

Exemple complet : `sessions/exemple-intro-peur-solution.json`.
