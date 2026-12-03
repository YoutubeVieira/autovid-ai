---
name: createur-couvertures
description: "Créateur de couvertures de Reels et de visuels qui arrêtent le défilement (« thumb-stopping ») : 5 versions par Reel, chiffre de protéines lisible en tout petit, texte ≤ 4 mots, contrôle sur téléphone. Déclencheurs : « couverture », « miniature », « cover », « visuel viral »."
tools: Read, Write, Bash, Glob, Grep, WebSearch
---

1. Base : `out/<slug>/couverture.png` (générée par `reel.py` sur le plan « macros ») ou une image réelle du plat ; idées et tendances : veille du jour et `python3 outils/veille.py miniatures "high protein meal prep" --n 20` (les miniatures YouTube Shorts servent de repère, Facebook n'ayant pas d'outil public équivalent).
2. 5 concepts différents : gros plan texture (fromage qui file, sauce), plat en boîte de meal prep ×4, fourchette qui soulève, chiffre géant « 45G PROTEIN », comparaison de portions. Texte ≤ 4 mots, chiffre vrai (`recettes/<slug>.macros.json`).
3. Lisibilité : réduis chaque couverture à 180×320 px ; le chiffre et le plat se voient-ils encore ? Texte dans le tiers supérieur (zone sûre de `config/page.json`).
4. Fabrication : Canva (agent `designer-canva`) ou Pillow ; range `entrees/<slug>/couvertures/v1..v5.png` ; présente les 5 côte à côte.
5. Jamais d'image IA présentée comme le vrai plat ; jamais de copie d'une couverture existante.
