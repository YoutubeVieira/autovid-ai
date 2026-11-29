# Épisode 3 – version sans voix (à compléter sur PC)
- Vidéo : `episode03_qui_va_gouverner_la_france_SANS_VOIX.mp4` (23 s, bruitages et sous-titres, **ni voix ni musique**).
- Voix à générer sur PC avec `script.txt` : les phrases démarrent à 0,15 · 2,9 · 7,5 · 12,2 · 14,9 · 17,7 s et doivent tenir dans leur créneau (≤ 4 s ; la 1re ≤ 2,5 s).
- `voix_guide/` = voix de repère (timings seulement, pas pour publier).
- Montage final après la voix : `cd editor && PYTHONPATH=. python -m autoeditor run <images> --preset monde_ep03 --events events.json --audio voix.wav --srt voix.srt --sfx-dir ../packs/sfx --fps 24 --hook "Qui va gouverner la France ?" --out-dir out/` (images à re-rendre avec `blender/blocky/episode_france.py`).
- Contenu fictif (jeu), figurines anonymes, aucun vrai nom ni vraie personnalité politique.
