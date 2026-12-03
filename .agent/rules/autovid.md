---
trigger: always_on
---

# AutoVid AI — 4 projets

Ce dépôt contient 4 projets indépendants : `autovid-shorts/` (Shorts, 7 styles, machine à Reels, analyses), `autovid-senior/` (gym douce pour seniors américains), `autovid-apps/` (applications web et mobiles) et `autovid-facebook/` (page Facebook US « 40g Protein Prep », Reels de recettes en Mode IA).

- Avant d'agir dans un projet, lis son `CLAUDE.md` (et `AGENTS.md` s'il existe) : il dit quel agent suit quelle demande.
- Les agents sont des fichiers `.claude/agents/<nom>.md` : quand une demande correspond à un agent, lis ce fichier et suis ses instructions, comme le ferait Claude Code.
- Les workflows `/video-…`, `/senior-…`, `/app-…`, `/facebook-…` couvrent les demandes courantes.
- Réponds en français ; le contenu destiné au public suit la langue du projet (anglais américain pour `autovid-senior` et `autovid-facebook`).
- Jamais : publier, programmer, dépenser (génération payante) ou mettre en production sans l'accord explicite de l'utilisateur ; coller une clé dans la conversation ; committer les médias de l'utilisateur (`entrees/`), les analyses (`analyses/`) ou les outils tiers (`externes/`).
