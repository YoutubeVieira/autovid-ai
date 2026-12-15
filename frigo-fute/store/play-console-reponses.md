# Réponses à saisir dans la Play Console (Frigo Futé)

À relire par toi avant d'envoyer : c'est toi qui déclares ces réponses à Google, et elles doivent rester vraies si l'application change.

## Application
- Nom : **Frigo Futé** · Application (pas un jeu) · **Gratuite** · identifiant : `app.frigofute.smartkitchen`
- Catégorie : **Cuisine et boissons** (ou Maison et décoration) · Langues : français (par défaut), anglais, portugais (Brésil)
- Textes, mots-clés et visuels : `fiche-play-store.md`, `icon-512.png`, `feature-graphic-1024x500.png`, `screenshots/{fr,en,pt}/`
- Contact développeur : ton e-mail et le site `mamiefaitmaison.fr`
- Politique de confidentialité : l'adresse de la page `/politique-confidentialite-frigo-fute/` (à publier d'abord, nom et e-mail complétés)

## Contenu de l'application
- **Accès à l'application** : toutes les fonctions sont accessibles sans identifiant (la synchronisation est facultative).
- **Publicités** : non.
- **Public cible** : 18 ans et plus (ou 13+). Ne pas cocher « enfants » : cela déclenche la règle Familles.
- **Questionnaire de classification (IARC)** : application utilitaire ; pas de violence, pas de contenu sexuel, pas de jeux d'argent, pas d'achat, pas de contenu généré par les utilisateurs partagé avec d'autres, pas de localisation. Résultat attendu : PEGI 3 / Tous publics.
- **Application santé / information médicale** : non. Les dates et allergènes sont indicatifs (le texte l'écrit dans l'application).
- **Application financière** : non (le suivi de budget est un simple carnet de dépenses alimentaires saisies à la main).

## Sécurité des données (formulaire)
- Collectez-vous ou partagez-vous des données utilisateur ? **Non, par défaut.** Tout est stocké sur l'appareil.
- Précision à vérifier : la **synchronisation facultative** (Profil) envoie aliments et listes de courses vers un site WordPress que l'utilisateur choisit lui-même, en HTTPS. Si tu proposes ce serveur au public, déclare « Informations personnelles : adresse e-mail » et « Informations sur les achats / autres données » comme **collectées, facultatives, chiffrées en transit, suppression possible** (route `DELETE /privacy/data`). Si tu ne l'ouvres pas au public, réponds « aucune donnée collectée ».
- Chiffrement en transit : oui (HTTPS obligatoire, sinon refus). Suppression des données : oui (Profil → « Supprimer toutes mes données »).
- Aucune donnée vendue ; aucun SDK publicitaire ou d'analyse.

## Autorisations Android
- Seule `INTERNET` est déclarée (pour la synchronisation facultative). Aucune caméra, localisation, contacts, micro ni stockage.

## Version technique
- Version cible Android : **API 36** (construite et lancée dans un émulateur Android 14 sur GitHub : 8 vérifications sur 8). Google relève cette exigence chaque année : si la console indique un autre minimum, dis-le-moi.
- Format envoyé : **.aab** signé par TA clé (voir `../PUBLIER-AUJOURDHUI.md`). Active « Play App Signing » à la création.
- Numéro de version : le workflow met le numéro d'exécution comme `versionCode` ; il augmente à chaque build.

## Rappel important
Le fichier `VERIFICATION-NE-PAS-PUBLIER.aab` produit par GitHub sans tes secrets est signé avec une clé jetable : **ne l'envoie jamais à Google**.
