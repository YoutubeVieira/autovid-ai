# Voix : autres packs gratuits et cloneur de voix intégré

## Pourquoi les voix actuelles ne vont pas
Supertonic et Piper restent des voix de synthèse : erreurs sur les lettres finales, nombres, noms propres, rythme monotone. Whisper-base se trompait même en les contrôlant ; on utilise Whisper small.

## Autres voix gratuites trouvées (téléchargeables depuis les releases GitHub de sherpa-onnx, vérifiées présentes)
| Pack | Langues | Licence | Remarque |
|---|---|---|---|
| Piper FR : siwis-medium, upmc-medium, tom-medium, gilles-low | français | variables (siwis CC BY 4.0, upmc CC BY-SA, tom AGPL, gilles CC0) | déjà testées : correctes mais robotiques |
| Kokoro multi-lang v1.0 / v1.1 | multi (voix FR : ff_siwis) | Apache-2.0 | plus naturel, mais une seule voix française |
| Supertonic 3 (10 voix) | multi | code MIT, modèle OpenRAIL-M (à reverifier) | nos voix actuelles |
| Pocket TTS (Kyutai) | anglais | clonage zéro-shot | pas de français : inutile ici |
| ZipVoice | chinois/anglais | – | pas de français |
Aucun pack de voix **humaine** française libre et vraiment expressive n'existe en téléchargement direct ici (Hugging Face est bloqué depuis ce serveur). Sur ton PC tu peux en tester d'autres (OpenVoice v2 – MIT, MeloTTS français – MIT) ; évite XTTS-v2 et F5-TTS (licences non commerciales).

## Cloneur intégré : `packs/voices/cloner.py` (kNN-VC, MIT)
Principe : la voix de base française (diction claire) est convertie vers le **timbre** d'une voix de référence. La diction reste celle de la base (donc moins de fautes), le timbre devient celui de la personne.
```
pip install torch torchaudio numpy soundfile sherpa-onnx
python packs/voices/cloner.py script.txt --out voix/ --ref ma_voix.wav --proprietaire "Prénom" --consent-oui --verify
```
- Référence : **ta propre voix**, 30 s à 5 min, sans bruit ni musique (un téléphone suffit). Plus c'est long et propre, mieux c'est.
- Sortie : `voice.wav`, `voice.json`, `voice.srt` (mêmes temps que la base : le montage fonctionne sans changement).
- `--topk` : 4 par défaut ; plus petit = plus proche de ta voix mais diction moins stable.
- Les poids (1,3 Go) se téléchargent automatiquement une fois (GitHub, bshall/knn-vc).

## Consentement et limites (obligatoires)
- Uniquement **ta voix** ou celle d'une personne qui a donné son **accord écrit** (mineur : accord d'un parent). **Jamais** une voix de personne publique, d'un proche sans accord ou d'un inconnu.
- L'outil exige `--consent-oui` et `--proprietaire`, et enregistre chaque clonage dans `packs/voices/voix_clonees/registre.json` (non versionné).
- Marquer la vidéo « contenu généré par IA ». Pas de contenu trompeur.
- **Non testé ici** : la conversion de timbre n'a pas pu être exécutée sur ce serveur (voir le message d'accompagnement). Premier essai à faire sur ton PC avec ta voix ; si le résultat est métallique, essaie un `--topk` plus grand et une référence plus longue.

## Chaîne recommandée sur PC
1. Écrire le texte (narrateur-français : phrases courtes, chiffres en lettres). 2. Générer la voix (base ou clonée). 3. `verifier_phonetique.py` (Whisper small). 4. Réécouter les phrases signalées. 5. Montage avec `voice.wav`.
