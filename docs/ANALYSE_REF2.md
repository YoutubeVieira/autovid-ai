# Analyse 2 – vidéo de référence (130 s) + vignettes du compte « Dans cette ville »
Source: la vidéo fournie (576×1024, 30 i/s, 130 s) et 4 captures de profil. Analyse de style uniquement: on reprend la grammaire (rythme, contraste, habillage), jamais les scènes, textes ou personnages.

## Couleurs
| Mesure | Réf. vidéo | Vignettes | Nos épisodes 0/2/4 |
|---|---|---|---|
| Saturation moyenne | 0,42 | 0,49 | 0,32 / 0,31 / 0,36 |
| Luminosité moyenne | 0,50 | 0,57 | 0,76 / 0,77 / 0,67 |
| Part de pixels sombres | 26 % | 14 % | 5 % / 3 % / 11 % |
| Part de pixels très saturés | 27 % | 39 % | 7 % / 5 % / 13 % |
**Teintes dominantes (pondérées par la saturation)** : orange 34-36 %, bleu 21-28 %, rouge 13 % (+10 %), vert 10-11 %, jaune 5-11 %. Quasi pas de violet/rose/cyan: la palette est chaude (orange/brique/ocre) contre un ciel bleu, avec du noir profond.
**Nuances principales** — vidéo: #C1C0BA béton clair · #060507 noir · #B0915A ocre · #151A23 nuit bleue · #678DB4 ciel · #34454C ardoise · #5E715D vert · #9E4D30 brique · #722015 rouge profond · #3B1C10 brun. Vignettes: #8A2C0E rouge-brun · #1C86E0 bleu vif · #DB9F52 ambre · #D6C2A6 sable · #F4F3F3 blanc · #425255 ardoise · #1B1B1E noir.
**Constat** : leur image est plus **contrastée et saturée**, avec 14-26 % de zones sombres (scènes de nuit, éclairages chauds, noir pour les compteurs). La nôtre est **claire et un peu fade** (luminosité 0,77, 3-5 % de sombre).
**Décors qui changent** : rue/foule, but de foot, bus, mur jaune, salon orange, scène noire avec compteur… un lieu et une couleur dominante par séquence.

## Plans et rythme
- 50 coupes en 130 s: **un plan toutes les 2,5 s** (médiane 2,2 s ; de 0,03 s à 7,3 s). 2 à 6 coupes par tranche de 10 s, plus dense au milieu (5-6).
- **1re coupe à 3,8 s** (le hook garde un plan large 3,8 s), 4 coupes avant 10 s. Nous: 9-12 coupes en 25-28 s, soit un plan toutes les 2,3 s: **même cadence**.
- Alternance: **plan large de foule/rue** → gros plan visage jaune (yeux écarquillés, bouche ouverte) → plan moyen d'un métier → insert d'objet (panneau, caisse, enceinte). Les expressions sont exagérées.
- Son: **-14,1 LUFS** (comme nous), LRA 10,8 LU, 5 silences seulement: voix + chanson/ambiance + bruitages en continu.

## Habillage (à reprendre en esprit)
1. **Sous-titres 1-3 mots**, blancs à contour noir, en bas-milieu; mot clé en jaune.
2. **Bandeau titre jaune en haut** avec ♪ nom du son ♪.
3. **Étiquettes de chapitre** en haut à gauche (« L'ENTRETIEN », « LE PERMIS », « MON MARIAGE ») pour structurer les séquences.
4. **Compteurs rouges** « 00:01.90 », **calendrier JOUR 10 → 29 → 30**, bandeaux « BASS BOOST », « PERDU » : le chiffre qui défile = tension et rétention.
5. **Structure en défi** : règle étrange (« résiste à X pendant 30 s, 1 000 000 € ») + progression par jours + chute (explosion). Confirme le format « Dans cette ville… ».
6. Carte de fin avec le nom du compte.

## Ce qu'on change chez nous (proposition)
1. **Étalonnage** : saturation ×1,25, contraste +10 %, légère vignette ; viser luminosité moyenne ≈ 0,55-0,6 (exposition Blender -1,0, vue « AgX/Filmic » ou courbe de contraste) pour plus de profondeur. Je peux l'ajouter au preset (`eq=saturation=1.25:contrast=1.1` + vignette).
2. **Plus de nuit et de lumière chaude** : au moins une séquence de nuit (rue éclairée, guirlandes) et du contre-jour doré par épisode ; palette cible orange/brique + bleu + rouge profond + noir.
3. **Un décor par séquence** (rue, terrain, bureau, bus, mur jaune) au lieu de toujours la même avenue.
4. **Habillage de chapitre et compteurs** : étiquette de séquence (« LES TERRAINS », « LES ACTIONS », « LES PROCHES »), compteur ou jour qui monte (ex. « JOUR 1 → 100 »).
5. **Expressions plus fortes** sur les gros plans (yeux et bouche exagérés), et plan large du hook tenu ~3 s puis coupe.
6. Garder nos garde-fous : pas de vrai nom politique (un de leurs titres cite une personnalité réelle: nous l'évitons), pas de monnaie réelle.
