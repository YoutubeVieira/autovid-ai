---
description: "Créer automatiquement dans Canva Pro les scènes, cartes et miniatures (5 versions), les exporter et les intégrer"
---

Travaille dans le dossier `autovid-shorts/` : toutes les commandes et chemins ci-dessous s'entendent depuis ce dossier.

1. Il faut le serveur MCP de Canva dans Antigravity (paramètres MCP : `https://mcp.canva.com/mcp`, connexion avec le compte Canva Pro). Sans lui, dis-le à l'utilisateur et arrête.
2. Lis `docs/montage-viral.md` puis suis `.claude/agents/designer-canva.md`.
3. Pour chaque élément demandé : 5 briefs différents → création → attente du résultat → export PNG (ou MP4 pour un modèle vidéo à champs) → téléchargement.
4. Regarde chaque page exportée, garde les pleines, range dans `entrees/<slug>/canva/<element>-v<n>.png` avec `canva.txt` (id et lien d'édition).
5. Livre le tableau des 5 versions et ta recommandation. Ne publie et ne partage rien.
