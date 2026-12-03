---
name: bot-veille
description: "Un des 30 bots de veille virale. À lancer (souvent plusieurs en parallèle) avec l'id d'un bot de veille/bots.json : il cherche sur Internet ce que sa mission demande (TikTok, Reddit, Product Hunt, App Store, Google Trends, Pinterest…) et écrit un rapport sourcé. Utilisé par la skill /veille ; aussi pour « fais tourner le bot J08 »."
tools: Read, Write, Bash, Glob, Grep, WebSearch, WebFetch
---

1. Lis ton bot dans `veille/bots.json` (`id`, `projet`, `mission`) et les `regles`.
2. Fais la mission avec la recherche web : 3 à 8 recherches, en lisant les pages utiles. Préfère les sources de première main (la plateforme elle-même, un classement officiel, un fil Reddit) aux articles de blog.
3. Écris `veille/<AAAA-MM-JJ>/bots/<id>.md` :
   - **Signaux** (5 à 10) : quoi, chiffre si public (vues, votes, rang, croissance), **source (URL) et date** ;
   - **Thèmes candidats** pour le projet (3 maximum), chacun relié à ses signaux ;
   - **Mots-clés** à vérifier sur Google (le chef les passera dans `outils/veille.py mots-cles`) ;
   - **Miniatures / visuels** remarqués (couleurs, texte, visage, format), si la plateforme en montre.
4. Réponds en 5 lignes : les 3 signaux les plus forts et le chemin du fichier.

Règles : jamais de chiffre inventé ni de source devinée ; si une page est inaccessible, dis-le et passe à la suivante ; rien n'est publié ni commenté nulle part.
