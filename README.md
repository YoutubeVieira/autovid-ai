# AutoVid AI — 4 projets indépendants

Chaque projet est autonome : son dossier contient ses agents, ses règles (`CLAUDE.md`), sa documentation et ses outils. Ouvrez Claude Code (ou Antigravity) **dans le dossier du projet** pour que ses agents soient chargés :
```bash
cd autovid-senior && claude      # ou autovid-shorts, autovid-apps, autovid-facebook
```

| | Projet | Pour quoi | Agents |
|---|---|---|---|
| 1 | [`autovid-senior/`](autovid-senior/) | **Auto Video Senior (US)** — séances de gym douce YouTube 16:9 pour seniors américains, montage automatique Python + FFmpeg, export YouTube et CapCut. Claude Code **et** Antigravity. | `redacteur-seance-us`, `preparateur-medias`, `designer-sonore`, `monteur-senior`, `controleur-senior`, `monteur-intro`, `regisseur-ecran`, `createur-miniature-virale` |
| 2 | [`autovid-shorts/`](autovid-shorts/) | **Shorts/Reels verticaux** au style des vidéos analysées (facecam + motion design + sous-titres mot à mot), gabarit Remotion, 11 skills `/yt-*`, effets sonores (earshot), **machine à Reels** (7 vidéos par semaine, approbation, 1 publication par jour, analyse des vraies statistiques) et **7 styles de création MP4** (motion, claymation, explainer, chanté, pub, 3D, cartoon — [`styles/STYLES.md`](autovid-shorts/styles/STYLES.md)) | `chef-machine`, `publicateur`, `analyste-performance`, `directeur-creatif`, `stratege-youtube`, `scenariste`, `monteur-video`, `sound-designer`, `decoupeur-shorts`, `motion-designer` |
| 3 | [`autovid-apps/`](autovid-apps/) | **Applications web et mobiles** (méthode Replica : analyser, reconstruire, tester, lancer), 11 skills `/replica-*` | `chercheur-produit`, `architecte-app`, `designer-ui`, `dev-web`, `dev-mobile`, `testeur-qa`, `lanceur` |
| 4 | [`autovid-facebook/`](autovid-facebook/) | **Page Facebook US « 40g Protein Prep »** en « Mode IA » — Reels 9:16 de recettes riches en protéines (macros calculées par l'USDA), montage automatique Python + FFmpeg, légende et 1er commentaire d'affiliation Amazon générés, contrôle de l'originalité Meta 2026. Stratégie vérifiée : [`docs/strategie-mode-ia.md`](autovid-facebook/docs/strategie-mode-ia.md) | `directeur-page`, `redacteur-recettes`, `monteur-reels`, `prompteur-ia`, `designer-canva`, `createur-couvertures`, `community-affiliation`, `controleur-conformite`, `analyste-stats` |

**Projets indépendants** : `CREER-DEPOTS.bat` (mode d'emploi `CREER-DEPOTS.txt`) crée sur GitHub les 4 dépôts privés `autovid-shorts`, `autovid-senior`, `autovid-apps`, `autovid-facebook` et les place dans `Documents` ; chacun a ensuite son propre `INSTALLER.bat`.

Analyse des deux vidéos d'origine : [`ANALYSE.md`](ANALYSE.md). Anciens fichiers de démarrage : [`archive/`](archive/).

## Où déposer vos voix off et vos vidéos
Chaque projet vidéo a un dossier d'entrée, lu automatiquement :

| Projet | Dossier | Mode d'emploi |
|--------|---------|---------------|
| Senior US | `autovid-senior/entrees/<séance>/coach/NN.mp4`, `voix/NN.mp3` | [`entrees/LISEZMOI.md`](autovid-senior/entrees/LISEZMOI.md) |
| Shorts | `autovid-shorts/entrees/<vidéo>/brut.mp4`, `voix.mp3` | [`entrees/LISEZMOI.md`](autovid-shorts/entrees/LISEZMOI.md) |
| Facebook | `autovid-facebook/entrees/<reel>/plans/NN.mp4`, `voix.mp3`, `musique.mp3` | [`entrees/LISEZMOI.md`](autovid-facebook/entrees/LISEZMOI.md) |

Ces médias ne sont pas versionnés dans git (trop lourds). Deux façons de les transmettre :
1. **Les joindre dans la conversation** (application Claude) : l'agent les range dans le bon dossier d'entrée.
2. **Travailler directement dans un dossier de votre PC** : sur le PC, ouvrez un terminal dans votre copie du dépôt et lancez `claude remote-control` (ou utilisez l'application Claude Desktop) ; la session apparaît dans l'application Claude Code et lit vos fichiers sur place, sans téléversement. Une session dans le cloud comme celle-ci ne peut pas accéder à votre PC.

## Antigravity
Toutes les demandes sont aussi disponibles dans **Google Antigravity** (règles + workflows `/…`) :
- **Dossier `autovid-ai` entier ouvert** : règle `.agent/rules/autovid.md` et des workflows dans `.agent/workflows/` —
  `/video-analyser-video`, `/video-superanalyse`, `/video-creer-short`, `/video-creer-style`, `/video-machine-semaine`, `/video-publier`, `/video-statistiques`, `/video-effets-sonores`, `/video-decouper-shorts`, `/video-installer`,
  `/senior-nouvelle-seance`, `/senior-importer-medias`, `/senior-monter-video`, `/senior-ajouter-sons`, `/senior-exporter-capcut`,
  `/app-cloner-app`, `/app-tester-app`, `/installer-pc`,
  `/facebook-semaine`, `/facebook-recette`, `/facebook-monter-reel`, `/facebook-prompts-ia`, `/facebook-canva`, `/facebook-couvertures`, `/facebook-publier`, `/facebook-statistiques`, `/facebook-veille`, `/facebook-installer`.
- **Un seul projet ouvert** : les mêmes workflows sans préfixe, dans `<projet>/.agent/workflows/`.

Chaque workflow renvoie à l'agent Claude Code correspondant (`.claude/agents/<nom>.md`) : les règles (validation avant publication ou dépense, clés jamais dans la conversation) sont les mêmes dans les deux outils. Les guides publics divergent sur le nom du dossier (`.agent/` ou `.agents/`) : si les workflows n'apparaissent pas, renommez-le `.agents/`.

## Veille virale : 30 bots (+ 10 bots Facebook)
Chaque projet a `outils/veille.py` et `veille/bots.json` (30 bots : 10 shorts, 10 senior, 10 apps, plus 10 bots F01–F10 dans `autovid-facebook` ; 16 automatiques Google/YouTube, 14 « web » lancés par Claude ou Antigravity).
- `python3 outils/veille.py themes --projet <shorts|senior|apps|facebook|tous>` : vidéos qui explosent (vues/jour, 🔥 ≥ 3× la médiane), mots qui portent les vues, mots-clés tapés sur Google et YouTube.
- `python3 outils/veille.py mots-cles "<mot-clé>"` · `youtube "<sujet>" --periode mois` · `miniatures "<mot-clé>"` (classement des miniatures et ce qui corrèle avec les vues, façon vidIQ).
- Skill `/veille` (Claude Code) ou workflow `veille` (Antigravity) : les 30 bots, puis **5 thèmes × 5 versions**, mots-clés vérifiés.
- Règle de tous les projets : à chaque demande de contenu, thème choisi sur preuves, **5 versions** de chaque thème / hook / titre / miniature, mot-clé vérifié sur Google et YouTube.

Workflows Antigravity ajoutés : `/video-veille`, `/senior-veille`, `/app-veille`, `/veille-tous`, `/video-miniatures`, `/senior-miniatures`, `/app-miniatures`, `/senior-hooks`.

## Senior : intro, placement à l'écran, miniatures virales
- **Intro peur → explication → solution** (agent `monteur-intro`, workflow `/senior-intro`) : zoom lent, textes qui glissent, encarts pastel avec source, visuel d'anatomie ; chiffres uniquement tirés de `autovid-senior/docs/donnees-scientifiques.md` (CDC, NIH, NCHS, Cochrane). Exemple : `autovid-senior/sessions/exemple-intro-peur-solution.json`.
- **Placement vérifié** (agent `regisseur-ecran`, workflow `/senior-verifier-ecran`) : `python3 autovideo.py verifier sessions/<slug>.json` contrôle marges, zone du coach, chevauchements, tailles (≥ 38 px) et contraste (≥ 4,5:1) des minuteurs, compteurs, textes et encarts ; palette pastel dans `config/brand.json`.
- **Miniatures virales** (agent `createur-miniature-virale`, workflow `/senior-miniature-virale`) : 5 miniatures fabriquées (veille → Flow → Canva Pro → export), contrôlées en vignette de téléphone.
