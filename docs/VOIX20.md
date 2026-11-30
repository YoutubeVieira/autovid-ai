# Les 20 voix de la série (hommes, femmes, ados, enfants, bébé, personnes âgées)
Fichier : `packs/voices/cast20.json` — usage : `python3 packs/voices/tts.py script.txt --out voix/ --cast-file cast20.json --cast <n>`.
Échantillons : `packs/voices/samples20/voix_NN.mp3` et `_les_20_voix_dans_lordre.mp3` (les 20 à la suite, 0,7 s entre chaque). Contrôle Whisper small : les 20 sont comprises (test d'intelligibilité, pas de beauté : à écouter).

| N° | Groupe | Voix | Moteur | Particularités |
|---|---|---|---|---|
| 1 | homme | Narrateur viral grave | supertonic 9 | effet narrateur viral |
| 2 | homme | Homme posé | supertonic 8 |  |
| 3 | homme | Jeune homme | supertonic 6 |  |
| 4 | homme | Voix chaude (Tom) | piper | AGPLv3 - à vérifier avant monétisation |
| 5 | homme | Animateur énergique | supertonic 7 | effet narrateur viral |
| 6 | femme | Narratrice douce | supertonic 0 |  |
| 7 | femme | Femme dynamique | supertonic 2 |  |
| 8 | femme | Voix claire (Kokoro) | kokoro 30 | CC BY 4.0 (SIWIS) - mention requise |
| 9 | femme | Présentatrice TV | supertonic 3 | effet narrateur viral |
| 10 | femme | Voix de pub chaleureuse | supertonic 0 | hauteur -0.5 demi-tons |
| 11 | ado | Ado garçon | supertonic 6 | hauteur +2.0 demi-tons |
| 12 | ado | Ado fille | supertonic 1 | hauteur +1.5 demi-tons |
| 13 | ado | Ado streamer | supertonic 5 | effet narrateur viral; hauteur +1.5 demi-tons |
| 14 | enfant | Petit garçon | supertonic 5 | hauteur +5 demi-tons |
| 15 | enfant | Petite fille | supertonic 1 | hauteur +3.0 demi-tons |
| 16 | enfant | Enfant rigolo | supertonic 3 | hauteur +4.0 demi-tons; effet: vibrato=f=6:d=0.1 |
| 17 | bébé | Bébé | supertonic 1 | hauteur +9 demi-tons; effet: vibrato=f=7:d=0.25 |
| 18 | âgé | Mamie | supertonic 4 | hauteur -1.5 demi-tons; effet: vibrato=f=5:d=0.12 |
| 19 | âgé | Papy | supertonic 8 | hauteur -1.0 demi-tons; effet: vibrato=f=4.5:d=0.1 |
| 20 | âgé | Vieux sage | supertonic 9 | hauteur -2.0 demi-tons; effet: lowpass=f=4500 |

## Ce sont des voix ORIGINALES, pas des copies
Chaque profil = moteur + hauteur + effets. Aucune ne reproduit une personne réelle ou un créateur « viral » : cloner la voix d'une personne publique sans son accord est interdit (droit à la voix/à l'image, règles TikTok sur l'usurpation) et l'outil ne le permet pas.
« Viral » = style narrateur TikTok (égaliseur + compression), pas une copie de quelqu'un.

## Cloner de vraies voix (avec accord)
Pour remplacer un profil par une voix réelle : volontaire consentant (toi, un proche **avec accord écrit**, un parent pour un enfant), 30 s à 5 min d'enregistrement propre, puis `python packs/voices/cloner.py script.txt --out voix/ --ref sa_voix.wav --proprietaire "Prénom" --consent-oui`. Le registre `packs/voices/voix_clonees/registre.json` garde la trace.
- **Enfants et ados** : seulement avec l'accord d'un parent/tuteur ; mieux vaut garder les voix d'enfants synthétiques ci-dessus.
- **Bébé** : pas de clonage (pas de parole) ; on garde le profil synthétique + les sons de bébé CC0 (rires, pleurs) du pack.
- **Personnes âgées** : possible avec l'accord de la personne.
- **Voix « virales » de créateurs réels** : non, sauf accord écrit du créateur.
