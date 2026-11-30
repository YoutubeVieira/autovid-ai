# Épisode 8 · Le cours de Léa (≈ 56 s)

Léa est un personnage ORIGINAL (figurine en blocs): prof de sport brésilienne, tenue de la France (maillot bleu, short blanc, casquette rouge, sifflet),
fond toujours bleu. Elle n'imite aucune présentatrice réelle: ton chaleureux, quelques mots portugais (« oi », « bora », « linda »), « ma chérie ».
Cours: échauffement, 1 squats (dix, comptés), 2 planche (20-30-40 s), 3 fentes, 4 sauts étoiles, étirements, appel à commenter prénom + sport.
Conseils généraux de remise en forme, sans promesse de résultat: ajouter « si tu as mal, arrête; au moindre doute, demande à un médecin ».

## Voix (à faire sur TON PC)
Script à instants fixes: `monde/episodes/ep08/script.txt`. Génération (comme Vivienne):

    python packs/voices/edge_local.py monde/episodes/ep08/script.txt --out monde/episodes/ep08/voix --voice fr-FR-VivienneMultilingualNeural --rate +6%

Pour l'accent brésilien: essaie une voix multilingue portugaise du brésil qui lit le français, par exemple
`--voice pt-BR-ThalitaMultilingualNeural` (NON TESTÉ ici; `edge-tts --list-voices | grep -i multilingual` donne les voix qui existent).
Garde l'accent léger et lisible: la voix doit rester compréhensible pour le public français. Voix de synthèse: marquer « contenu généré par IA ».

## Montage
    # images (≈ 1 h 40 de rendu CPU à 540×960)
    python blender/blocky/episode_sport.py -- --voice monde/episodes/ep08/voix --out frames --res 540 960 --samples 8
    cd editor && PYTHONPATH=. python -m autoeditor run <frames> --preset monde_ep08 --events <frames>/events.json --audio ../monde/episodes/ep08/voix/voice.wav --srt ../monde/episodes/ep08/voix/voice.srt --sfx-dir ../packs/sfx --fps 24 --hook "Cours de sport avec Léa : 30 jours." --out-dir out08
