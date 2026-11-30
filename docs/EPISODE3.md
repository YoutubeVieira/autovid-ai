# Épisode 3 – « La France » : le monde se gouverne
**Idée** : le premier à commenter choisit le régime de la France (président, roi ou empereur) ; puis les postes se remplissent dans l'ordre d'arrivée : premier ministre, ministres, maires, patrons. Premier arrivé, premier servi.

## Règles du jeu (appliquées par `monde.py`)
| Étape | Règle | Résultat à l'écran |
|---|---|---|
| 1. Le chef | Le **premier** commentaire « président / roi / empereur » fixe le régime (république, royaume, empire). Les autres chefs sont refusés. | écharpe tricolore (président), couronne dorée (roi), couronne rouge (empereur) |
| 2. Le gouvernement | « Premier ministre » (1 poste), « ministre » (15 postes, avec portefeuille : « ministre de la santé »). **Impossible avant qu'un chef existe.** | costume noir + haut-de-forme (PM), mallette (ministres) |
| 3. Les territoires | « Maire » (illimité, un par commentaire accepté) | écharpe + chapeau de maire |
| 4. L'économie | « Patron / propriétaire / PDG … » (+ nom de l'entreprise si fourni) | chemise blanche, casquette, mallette |
| 5. Le peuple | tous les autres : métier libre (boulanger, pompier…) | habitants comme avant |
Ordre = ordre des commentaires (fichier chronologique). Poste déjà pris -> « poste déjà pris », régime déjà fixé -> refus avec raison affichée dans `episode.json` (`ecartes`).

## Déroulé en deux temps (recommandé)
- **Épisode 3 (appel, ~20 s)** : `monde/episodes/ep03/annonce_script.txt` — hook « Dans ce monde, le premier qui commente devient le chef de la France ». Pas de personnages : la France vide, trône/estrade, drapeau.
- **Épisode 4 (résultat, 25-30 s)** : on couronne les vrais premiers commentateurs. Commande : `python3 monde/monde.py ajouter --episode 4 --titre "La France a un chef" --pays France --de-pays "de la France" --commentaires commentaires_ep03.txt` puis `hook`, voix, `beats`, `realisation.py`, rendu (`episode_monde.py --decoupage`) comme l'épisode 2.
- Puis **Épisode 5** : autre pays / les maires et les patrons ; épisode « résumé » > 1 min pour la monétisation.

## Hook et suite (voir docs/HOOKS.md)
Hook : « Dans ce monde, le premier qui commente devient le chef de la France. » (format lieu/règle n°1 + règle simple). Variante B pour comparer : « Qui sera le président de la France ? ». Test A/B : même vidéo, seules les 3 premières secondes changent.

## Garde-fous (important)
- Seul le **prénom** est utilisé. Aucun vrai politicien : les noms de personnalités politiques sont filtrés (Macron, Poutine, Trump, Biden…) ; pas de satire de personnes réelles ni de contenu politique partisan. Le jeu est fictif : « président de la France » dans NOTRE monde.
- Pas d'incitation à haïr ni d'extrémisme (insultes, termes interdits déjà écartés). TikTok peut classer un contenu « politique » : éviter les slogans de partis, les appels au vote réel.
- « Premier arrivé » : le fichier de commentaires doit respecter l'ordre réel (heure TikTok). Ne jamais inventer de commentateurs ni de faux chiffres : le fichier `exemple_gouvernement.txt` est FICTIF (test).
- Demander l'accord d'apparaître (« en commentant, tu acceptes d'apparaître dans la série »).
- Apparence neutre (pas de genre déduit d'un prénom) : le titre reste tel qu'écrit (« présidente », « roi »).

## Étapes suivantes (à faire)
1. Valider le déroulé (2 épisodes) et les postes (autres : juge, policier, général, journaliste ?).
2. Scène « France » : drapeau tricolore, estrade, bâtiments officiels (version générique, sans lieux protégés).
3. Voix/hooks de l'épisode 3 (narrateur-francais), rendu, publication, puis récupérer les vrais commentaires.
