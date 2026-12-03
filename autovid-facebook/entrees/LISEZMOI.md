# Vos fichiers (jamais versionnés)

```
entrees/<slug>/
├── plans/01.mp4 … 09.mp4   ← un fichier par plan du Reel (numéros de reels/<slug>.json)
├── voix.mp3                ← voix off (votre voix, ou voix IA générée dans Canva Pro / CapCut)
├── musique.mp3             ← musique libre de droits (mise automatiquement à 18 %)
├── ia/                     ← images générées (prompts.md, registre.md)
├── canva/                  ← exports Canva (carrousels, stories)
└── couvertures/            ← 5 couvertures
```

**Tourner** (téléphone + trépied) :
- Vertical 9:16, 1080×1920 ou plus, 30 i/s, lumière naturelle de face, plan de travail dégagé.
- Même cadrage d'une vidéo à l'autre : vue du dessus pour les découpes et le dressage, 45° pour la cuisson.
- Un geste = un plan de 2 à 4 s (on coupe au montage) ; filmez chaque étape un peu plus long que nécessaire.
- Le plat fini, la texture (sauce, fromage qui file), la boîte de meal prep fermée : toujours filmés pour de vrai.
- Le son de cuisson (grésillement) est un atout : gardez-le.

`python3 reel.py verifier reels/<slug>.json` liste les plans encore manquants ; tant qu'un plan manque, un carton gris indique quoi filmer.
