# Auto Video Senior (US) — Gentle Senior Fitness

> **Dépôt indépendant.** Installation sur un PC Windows : [`INSTALLER.bat`](INSTALLER.bat) (mode d'emploi : [`INSTALLER.txt`](INSTALLER.txt)). Claude Code : agents dans `.claude/agents/`, règles dans `CLAUDE.md`. Antigravity : `AGENTS.md`, `.agent/rules/`, `.agent/workflows/`. Historique antérieur : dépôt `autovid-ai`.

Générateur automatique de séances de **gym douce pour seniors américains** (YouTube, 16:9), dans le style du kit *Gym Douce Senior* : coach en plein écran, quelques textes discrets posés sur la vidéo, aucun cadre.

```
séance (JSON) ──► autovideo.py (Python + FFmpeg) ──► MP4 1080p + YouTube (titre, description, chapitres, SRT)
                                                  └─► dossier CapCut (vidéo sans texte, calque transparent, SRT, timeline)
```

## Ce qui est généré automatiquement
| Élément | Détail |
|---------|--------|
| Plan de séance | 10, 20 ou 30 min, objectif équilibre / force / mobilité, à partir de `config/exercises.json` (15 exercices avec variante chaise) |
| Habillage | nom de la chaîne, `02 / 08`, nom de l'exercice, chronomètre `00:28`, barre fine, consigne, encouragement, flèche de mouvement, « Next: … » pendant le repos, rappel de sécurité |
| Animations | fondus 0,35–0,5 s, flèche ~1 s, aucun flash ni zoom |
| Chronomètre | calculé depuis le début et la fin de chaque segment (jamais un minuteur indépendant), ou compteur de répétitions `08 / 12` |
| Lisibilité | chaque texte passe en blanc avec halo sombre si le décor derrière lui est sombre (sinon olive avec halo beige) |
| Audio | voix off par segment (fichiers ou synthèse vocale), musique sous la voix, AAC 48 kHz |
| Effets sonores | doux et rares, placés d'après la timeline : souffle au début des exercices, cloche de repos, cloche de fin (`sons/`) ; crédits repris dans la description |
| YouTube | `title.txt`, `description.txt` (chapitres + avertissement médical US + hashtags), `captions.en.srt` |
| CapCut | voir plus bas |

## Installation
```bash
cd autovid-senior
pip install -r requirements.txt     # numpy, Pillow ; FFmpeg doit être installé
```
Les polices (Montserrat, Inter, Roboto Mono, licence OFL) sont dans `fonts/`.

## Exemple de 50 secondes
`sessions/exemple-50s.json` : intro (7 s), « March in Place » avec chronomètre et flèche (20 s), « Heel Raises » avec compteur de répétitions et rappel de sécurité (20 s), fin (3 s). C'est la séance de départ à réutiliser : déposez vos fichiers dans `entrees/exemple-50s/` et relancez le rendu.

## Utilisation
```bash
python3 autovideo.py plan --minutes 10 --focus balance        # → sessions/balance-10min.json
python3 autovideo.py check sessions/balance-10min.json        # timeline + avertissements
python3 autovideo.py still sessions/balance-10min.json --at 9 # image de contrôle
python3 autovideo.py render sessions/balance-10min.json       # vidéo finale
python3 autovideo.py render sessions/balance-10min.json --preview --until 60   # aperçu rapide
python3 autovideo.py render sessions/balance-10min.json --alpha              # + calque transparent pour CapCut
```

### Brancher vos médias : dossier `entrees/`
Déposez vos fichiers dans `entrees/<slug>/` — ils sont trouvés automatiquement (mode d'emploi : [`entrees/LISEZMOI.md`](entrees/LISEZMOI.md)) :
```
entrees/exemple-50s/coach/defaut.mp4   ← ou 02.mp4, 03.mp4… un clip par segment
entrees/exemple-50s/voix/02.mp3        ← ou voix/complete.mp3 pour une piste unique
entrees/exemple-50s/musique.mp3
```
`python3 autovideo.py check sessions/exemple-50s.json` affiche le numéro de chaque segment et les fichiers trouvés. L'agent `preparateur-medias` (ou le workflow Antigravity `/importer-medias`) range vos fichiers et ajuste les durées.

- **Coach** : vidéo ou image, n'importe quel format (recadrage 16:9 automatique, boucle si trop court). Sans coach, une silhouette sert d'emplacement.
- **Voix off** : vos enregistrements (ci-dessus), ou une commande de synthèse vocale dans `config/brand.json`, par exemple :
  ```json
  "tts": { "command": "edge-tts --voice en-US-AriaNeural --text {text} --write-media {out}" }
  ```
  (n'importe quel outil qui écrit un fichier audio fonctionne ; `{text}` et `{out}` sont remplacés.)
- **Effets sonores** : `entrees/<slug>/sons/exercise_start|rest_start|outro.mp3` remplacent les sons par défaut de `sons/`. Sons libres : `python3 outils/chercher-sons.py "soft chime" --liste` (Openverse, à lancer sur votre PC ; CC0 par défaut).
- **Earshot** : `bash outils/installer-earshot.sh` sur votre PC (Windows : `outils\installer-earshot.ps1`) installe l'outil qui fabrique les sons et déclare son serveur MCP à Claude Code ; skills `earshot` et `real-sound` dans `.claude/skills/`. Les sons par défaut en viennent (`sons/SOURCES.md`).
- **Musique** : `entrees/<slug>/musique.mp3`, ou par défaut `"music": { "file": "…", "volume": 0.10 }` dans `config/brand.json`.
- **Texte à gauche** si le coach est à droite : `"text_side": "left"` sur le segment. Forcer le ton : `"text_tone": "light"` (blanc) ou `"dark"` (olive).

## Dépôt sur CapCut
CapCut n'a **pas d'API de dépôt** : le générateur prépare `out/<slug>/capcut/`, à glisser dans CapCut (bureau ou web) ou dans CapCut Cloud.

| Fichier | Usage |
|---------|-------|
| `<slug>_final.mp4` | vidéo terminée, prête pour YouTube |
| `<slug>_clean.mp4` | coach + voix + musique **sans texte** : piste principale pour retoucher |
| `<slug>_overlay_alpha.mov` | (avec `--alpha`) tout l'habillage sur fond transparent, à poser au-dessus |
| `captions.en.srt` | *Captions → Import* (UTF-8) ; on peut aussi y appliquer la synthèse vocale de CapCut |
| `stills/*.png` | habillage de chaque segment en PNG transparent |
| `timeline.csv` | début et fin de chaque segment |

Le calque transparent est en QuickTime Animation (≈ 2 Mo/s ; `--alpha prores` pour ProRes 4444, ≈ 13 Mo/s). La documentation de CapCut ne précise pas s'il conserve la transparence de ces formats : **testez sur quelques secondes** ; si le fond devient noir, utilisez `<slug>_final.mp4`.

## Montage avec Claude Code et Antigravity
Les deux assistants partagent les mêmes règles : **`AGENTS.md`** (langue, style, sécurité, procédure de contrôle).

| | Claude Code | Google Antigravity |
|---|---|---|
| Règles | `CLAUDE.md` (importe `AGENTS.md`) | `AGENTS.md` + `.agent/rules/gym-douce-senior.md` |
| Créer une séance | agent `redacteur-seance-us` | workflow `/nouvelle-seance` |
| Ranger voix off / vidéos | agent `preparateur-medias` | workflow `/importer-medias` |
| Effets sonores | agent `designer-sonore` | workflow `/ajouter-sons` |
| Monter la vidéo | agent `monteur-senior` | workflow `/monter-video` |
| Préparer CapCut | agent `monteur-senior` | workflow `/exporter-capcut` |
| Contrôle qualité | agent `controleur-senior` | (étapes de contrôle dans `/monter-video`) |

Ouvrir le dossier `autovid-senior/` comme espace de travail (Antigravity) ou y lancer `claude`.
Antigravity : les guides publics divergent sur le nom du dossier (`.agent/` ou `.agents/`) ; `.agent/` est lu par toutes les versions documentées. Si vos règles n'apparaissent pas, renommez-le `.agents/`.

## Charte
Kit d'origine (français) : `docs/kit-gym-douce-senior.md` et `docs/kit-config-fr.json`. Version US : `config/brand.json` — couleurs, polices, positions, durées d'animation et tous les textes à l'écran (« REST », « Great job! », rappel de sécurité…) se changent là, sans toucher au code.

## Veille virale : 30 bots
Chaque projet a `outils/veille.py` et `veille/bots.json` (30 bots : 10 shorts, 10 senior, 10 apps ; 16 automatiques Google/YouTube, 14 « web » lancés par Claude ou Antigravity).
- `python3 outils/veille.py themes --projet <shorts|senior|apps|tous>` : vidéos qui explosent (vues/jour, 🔥 ≥ 3× la médiane), mots qui portent les vues, mots-clés tapés sur Google et YouTube.
- `python3 outils/veille.py mots-cles "<mot-clé>"` · `youtube "<sujet>" --periode mois` · `miniatures "<mot-clé>"` (classement des miniatures et ce qui corrèle avec les vues, façon vidIQ).
- Skill `/veille` (Claude Code) ou workflow `veille` (Antigravity) : les 30 bots, puis **5 thèmes × 5 versions**, mots-clés vérifiés.
- Règle de tous les projets : à chaque demande de contenu, thème choisi sur preuves, **5 versions** de chaque thème / hook / titre / miniature, mot-clé vérifié sur Google et YouTube.

### Hooks seniors (Pexels, Pixabay)
Agent `chasseur-hooks` : 5 intros par thème avec des vidéos libres (`outils/stock-videos.py`, clés gratuites dans `.env`), assemblées en plans courts (`outils/monter-hook.py`), analysées avec `outils/analyser-video.py --profil hook` et corrigées jusqu'à 100/100. Le mix est normalisé à -14 LUFS.
