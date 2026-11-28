# Épisode 4 – « Ton terrain gratuit »
**Hook (question)** : « Qui va posséder la tour Eiffel ? » (variante B pour test : « Et si tu possédais le Louvre ? »). On annonce dès le début **ce qu'on va découvrir** : des terrains vides à gagner, gratuits.
## Script (22,8 s de voix) – `monde/episodes/ep04/script.txt`
1. Qui va posséder la tour Eiffel ? 2. Des terrains vides attendent leur propriétaire. 3. Le premier qui commente gagne le sien, gratuit. 4. Dans notre monde, deviens riche avec des actions. 5. Ajoute un proche, loin de toi ou parti : il aura sa place. 6. Écris ton prénom et ton terrain. 7. Partage avec un ami ou une amie.
## Ce qu'on voit (scène `blender/blocky/episode_terrains.py`)
Avenue avec 6 **terrains vides** (sol vert, bordure dorée, panneau « TERRAIN LIBRE · TOUR EIFFEL / LOUVRE / ARC DE TRIOMPHE / CHAMPS-ÉLYSÉES / NOTRE-DAME / VERSAILLES ») → un coureur plante son drapeau sur le terrain Tour Eiffel (« TERRAIN GRATUIT ») → graphique d'actions qui monte + pièces (bandeau « MONNAIE FICTIVE · JEU ») → un proche arrive de loin et un souvenir avec auréole prend sa place (« AJOUTE UN PROCHE ») → la foule fête.
## Règles de jeu (`monde.py`)
- « Prénom, terrain Tour Eiffel » : **premier arrivé, premier servi** (un terrain = un propriétaire, 8 parcelles : tour eiffel, louvre, arc de triomphe, champs-élysées, notre-dame, mont saint-michel, versailles, sacré-cœur). Terrain déjà pris → refusé avec le nom du gagnant.
- « actions / investisseur / bourse / riche » → investisseur (costume, haut-de-forme doré).
- « Prénom, parti » (ou disparu, au ciel, en souvenir) → figurine avec auréole et fleur, dite « parti, mais jamais oublié ». « Prénom, loin » (étranger, expatrié, distance) → figurine voyageuse, dite « loin d'ici, mais avec nous ».
- Épisode de résultat : `python3 monde/monde.py ajouter --episode 5 --titre "Les terrains sont gagnés" --commentaires commentaires_ep04.txt` (fichier dans l'ordre réel).
## Garde-fous
- **Monnaie et actions fictives uniquement** : pas de conseil financier, pas de promesse de gain réel, pas de lien avec de vrais produits. Garder le bandeau « jeu » et la formule « dans notre monde ».
- « Gratuit » = gratuit dans le jeu (aucun achat). Les monuments sont montrés comme parcelles génériques (pas de reproduction de bâtiments protégés).
- **Proches partis** : respect et sensibilité. N'utiliser que le prénom donné par la personne qui commente (un proche, pas une personnalité publique), jamais de moquerie ; ton doux (« parti, mais jamais oublié ») ; retirer à la demande de la famille.
- Les figurines de ce test sont anonymes ; les vrais prénoms n'apparaissent qu'avec les vrais commentaires (accord d'apparaître).
