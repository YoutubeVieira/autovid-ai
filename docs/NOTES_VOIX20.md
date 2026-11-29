# Notes des 20 voix pour la série
Méthode (reproductible : `python3 packs/voices/noter_voix.py cast20.json`) :
- **Clarté /10 (mesurée)** : Whisper small réécoute 4 phrases-pièges de la série (chiffres, « habitants », prénoms, « T-rex »). 10 = aucune erreur, 0 = 60 % d'erreurs ou plus.
- **Adéquation /10 (mon jugement éditorial)** : à quel point la voix colle au rôle prévu. **Je n'ai pas écouté les voix** : cette partie est une estimation, pas une écoute.
- **Note /10** = 0,6 × clarté + 0,4 × adéquation, −1 si licence à vérifier/mention obligatoire (⚠).
Limites : 4 phrases, une seule génération (le moteur varie d'un essai à l'autre) ; Whisper se trompe parfois seul ; la beauté et le naturel ne sont pas mesurés. À confirmer **à l'oreille**.

| Rang | N° | Voix | Groupe | Clarté /10 (mesurée) | Adéquation /10 (mon jugement) | **Note /10** | Erreurs Whisper | Mots/s | Hauteur | Rôle conseillé |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 19 | Papy | âgé | 8.8 | 8 | **8.5** | 7 % | 1.99 | 115 Hz | Papy |
| 2 | 20 | Vieux sage | âgé | 8.5 | 7 | **7.9** | 9 % | 1.83 | 85 Hz | sage / maire / roi |
| 3 | 3 | Jeune homme | homme | 7.7 | 8 | **7.8** | 14 % | 2.3 | 95 Hz | narration jeune, Robin |
| 4 | 11 | Ado garçon | ado | 8.2 | 7 | **7.7** | 11 % | 2.4 | 105 Hz | habitant ado |
| 5 | 6 | Narratrice douce | femme | 7.7 | 7 | **7.4** | 14 % | 2.16 | 193 Hz | narratrice douce, épisodes calmes |
| 6 | 15 | Petite fille | enfant | 6.8 | 8 | **7.3** | 19 % | 2.3 | 258 Hz | petite habitante |
| 7 | 18 | Mamie | âgé | 6.0 | 9 | **7.2** | 24 % | 1.97 | 155 Hz | Mamie (personnage) |
| 8 | 8 | Voix claire (Kokoro) ⚠ | femme | 7.7 | 8 | **6.8** | 14 % | 2.34 | 216 Hz | narratrice claire (mention CC BY) |
| 9 | 4 | Voix chaude (Tom) ⚠ | homme | 7.7 | 7 | **6.4** | 14 % | 2.42 | 137 Hz | voix chaude, habitant adulte |
| 10 | 1 | Narrateur viral grave | homme | 4.7 | 9 | **6.4** | 32 % | 2.22 | 91 Hz | narration principale / hook (style viral) |
| 11 | 14 | Petit garçon | enfant | 4.8 | 8 | **6.1** | 31 % | 2.25 | 176 Hz | petit habitant |
| 12 | 5 | Animateur énergique | homme | 4.8 | 8 | **6.1** | 31 % | 2.76 | 100 Hz | hook et appel à l'action énergiques |
| 13 | 10 | Voix de pub chaleureuse | femme | 6.0 | 6 | **6.0** | 24 % | 2.06 | 190 Hz | voix de pub, pauses sponsor/CTA |
| 14 | 17 | Bébé | bébé | 6.5 | 5 | **5.9** | 21 % | 1.88 | 364 Hz | bébé (sons plutôt que paroles) |
| 15 | 9 | Présentatrice TV | femme | 5.0 | 7 | **5.8** | 30 % | 2.59 | 198 Hz | annonces façon TV (résultats, paliers) |
| 16 | 7 | Femme dynamique | femme | 4.2 | 8 | **5.7** | 35 % | 2.23 | 170 Hz | habitantes dynamiques |
| 17 | 16 | Enfant rigolo | enfant | 4.5 | 7 | **5.5** | 33 % | 2.7 | 250 Hz | enfant comique |
| 18 | 12 | Ado fille | ado | 4.5 | 7 | **5.5** | 33 % | 2.5 | 222 Hz | habitante ado |
| 19 | 13 | Ado streamer | ado | 2.3 | 7 | **4.2** | 46 % | 2.45 | 145 Hz | ado streamer, humour |
| 20 | 2 | Homme posé | homme | 1.2 | 7 | **3.5** | 53 % | 2.3 | 117 Hz | annonces calmes, ministres |

## Casting conseillé pour la série
- **Narration principale** : n°3 Jeune homme (la plus nette parmi les hommes) ; n°1 Narrateur viral si on veut plus de punch (un peu moins net : écrire des phrases simples).
- **Narratrice** : n°6 Narratrice douce ou n°8 Voix claire (⚠ mention CC BY 4.0).
- **Mamie** : n°18 ; **Papy** : n°19 (la plus nette) ; **Robin** : n°3 ou n°11 ; **maire / roi** : n°20.
- **Enfants** : n°15 (nette) ; **bébé** : n°17 pour les sons plutôt que les phrases.
- **À éviter pour les phrases importantes** : n°2 (53 % d'erreurs), n°13 (46 %).
- Voix « 5 » (animateur) : bon pour les hooks courts, pas pour les chiffres.
