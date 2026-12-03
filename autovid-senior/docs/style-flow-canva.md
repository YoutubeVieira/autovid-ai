# Style « anatomie 3D bleue » — images sur Flow, montage sur Canva

Partage des rôles :
- **Flow** (Google, labs.google/flow) fabrique les images et clips : anatomie 3D, fonds, ambiances. Flow n'a pas d'accès automatique depuis Claude : l'agent `prompteur-flow` écrit les prompts, l'utilisateur les lance dans Flow et dépose les images dans `entrees/<slug>/flow/`.
- **Canva Pro** fait la mise en page et le montage (textes, ombres, flous, dégradés, enchaînement) : agent `designer-canva`, via le connecteur Canva.
- Règle du kit d'origine : **les postures d'exercice restent des vidéos réelles** (coach, Pexels, Pixabay) ; l'IA sert aux visuels d'anatomie, fonds et ambiances, car elle déforme souvent les membres et les appuis.

## 1. Bible de style (à copier telle quelle dans chaque prompt Flow)
> **3D medical illustration, translucent glowing blue human body (X-ray hologram look), deep navy background, the target muscle or organ highlighted in warm orange with a soft glow, clean studio lighting, high contrast, centered subject with empty space on the left for a title, no text, no letters, no logos, no extra limbs, anatomically plausible.**

- Palette : bleu électrique / cyan pour le corps, **orange** pour la zone qui travaille (une seule à la fois), fond bleu nuit ; accents de dégradé « style Canva » **turquoise `#00C4CC` → violet `#7D2AE8`**.
- Toujours **espace libre à gauche** (titre) ; sujet à droite ou au centre.
- Personne ou corps anatomique : **corps entier dans le cadre**, de la tête aux pieds, avec de l'espace au-dessus et en dessous (ajouter au prompt : *full body visible from head to feet, with space above the head and below the feet*).
- Interdits : texte généré dans l'image, mains déformées, sang, organes réalistes « gore », visages de vraies personnes.

## 2. Textes qui ressortent (réglages Canva)
| Élément | Réglage |
|---|---|
| Police | sans-serif très épaisse : **Montserrat ExtraBold / Black**, Anton, League Spartan ; ≤ 3–4 mots en capitales |
| Couleur | blanc pur ; chiffre ou mot clé en **jaune `#FFD43B`** ou orange (rappel de la zone qui travaille) |
| Ombre (Effets → Ombre) | **décalage 8–15, flou 30–50, transparence 40–60 %**, couleur noire ou bleu nuit : une « petite ombre derrière, un peu floue » qui décolle le texte sans faire de halo sale |
| Variante « gros chiffre » (style affiche) | chiffre énorme jaune, **ombre décalée nette** (décalage 10–20, flou 0–10) pour un effet 3D, comme les affiches promotionnelles |
| Contour (Effets → Contour) | 0 sur fond flou ; 4–8 px noir seulement sur une photo chargée (miniatures) |
| Fond derrière le texte | jamais de bandeau opaque : **copie de l'image floutée** (Modifier l'image → Ajuster → Flou 40–70) ou dégradé turquoise → violet à 60–80 % d'opacité |
| Étiquette d'anatomie | petite pastille arrondie (bleu nuit 70 %, texte blanc 26–32 px) + trait fin vers la zone orange |

## 3. Composition d'une scène (16:9 séances, 9:16 Shorts)
1. **Fond** : image Flow floutée (ou fond bleu nuit + dégradé turquoise → violet).
2. **Sujet** : image Flow nette (corps bleu, zone orange), à droite.
3. **Titre** : à gauche, avec ombre douce ; sous-titre plus petit.
4. **Étiquette** pointant la zone orange.
5. Zones sûres et tailles : `docs/montage-viral.md`.

## 4. Montage dans Canva
- Durée d'une scène d'anatomie : **3 à 5 s**, la zone orange s'allume pendant l'effort (animation Canva « Fondu » ou « Pulsation » sur l'étiquette).
- Animations de texte douces : **Fondu** ou **Montée** (0,4–0,6 s) ; jamais de clignotement (public senior).
- Transitions entre scènes : fondu enchaîné 0,3–0,5 s.
- Export : MP4 1080p ; la scène rejoint la séance comme plan (`entrees/<slug>/coach/NN.mp4`) ou comme incrustation.

## 5. Transparence (obligatoire)
- YouTube : une scène réaliste générée par IA impose l'étiquette « contenu modifié ou synthétique » à la publication ; une illustration anatomique stylisée n'est en général pas concernée, en cas de doute, déclarer.
- Ne jamais présenter un personnage IA comme coach ou expert santé.
- Registre : `entrees/<slug>/flow/registre.md` (image, outil, prompt, IA oui/non).

## Sources
[Canva — ombre sur le texte (Jotform)](https://www.jotform.com/blog/how-to-add-drop-shadow-in-canva/) · [effets de texte Canva (Font Bundles)](https://fontbundles.net/design-school/how-to-use-canva-text-effects) · [ombre dans Canva (Clueso)](https://clueso.io/tutorials/how-to-add-shadow-in-canva) · [style hologramme bleu (Adobe Stock)](https://stock.adobe.com/images/ai-generated-image-of-large-and-small-intestines-in-glowing-blue-holographic-form-combining-physical-anatomy-with-futuristic-digital-ui-elements-in-a-cybernetic-style/1507729490) · [mise en évidence des structures (Virtual Body)](https://www.virtual-body.org/3d-navigators/inner-organs/x-ray-images/) · [Google Flow](https://labs.google/fx/tools/flow)
