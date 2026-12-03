# Dossier d'entrée — vos vidéos et voix off

Déposez vos fichiers ici, un dossier par séance (même nom que le `slug` du fichier `sessions/<slug>.json`).
Le générateur les trouve tout seul : aucun chemin à écrire dans la séance.

```
entrees/<slug>/
├── coach/
│   ├── defaut.mp4      ← clip utilisé pour tous les segments sans clip propre (facultatif)
│   ├── 02.mp4          ← clip du segment 02 (01 = intro)
│   └── 03.mov
├── voix/
│   ├── 01.mp3          ← voix off du segment 01…
│   ├── 02.wav
│   └── complete.mp3    ← OU une seule piste pour toute la séance (commence à 0:00)
├── sons/
│   ├── exercise_start.mp3  ← remplace le souffle de transition (facultatif)
│   ├── rest_start.mp3      ← remplace la cloche de repos
│   └── outro.mp3           ← remplace la cloche de fin
└── musique.mp3         ← musique de fond (facultatif, mise sous la voix)
```

- **Numéros** : `python3 autovideo.py check sessions/<slug>.json` affiche le numéro de chaque segment et les fichiers trouvés (ou `—`).
- **Formats** : vidéo `.mp4 .mov .m4v .webm .mkv`, image `.png .jpg .webp`, audio `.mp3 .wav .m4a .aac .ogg .flac`. Toute taille ou orientation : la vidéo n'est **jamais recadrée** ; si elle n'est pas en 16:9 (téléphone vertical, carré), elle est posée entière sur un fond flou fait d'elle-même. Elle est bouclée si elle est plus courte que le segment.
- **Filmer le corps complet** : caméra fixe à hauteur de hanche, à 3–4 m, de la tête aux pieds avec une marge d'environ une main au-dessus de la tête (bras levés compris) et sous les pieds, chaise comprise. `python3 autovideo.py verifier sessions/<slug>.json` détecte un corps qui touche le bord (tête, pieds, bras coupés).
- **Voix trop longue** : `check` le signale ; allongez le segment (`duration`) ou raccourcissez l'enregistrement.
- Un chemin écrit dans la séance (`"coach"`, `"voice"`) reste prioritaire sur ce dossier.

Ces fichiers ne sont pas versionnés dans git (trop lourds) : seuls ce mode d'emploi et les dossiers vides le sont.
