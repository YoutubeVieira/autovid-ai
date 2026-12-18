# Publier Frigo Futé aujourd'hui : 4 voies

Rien n'est publié tant que tu n'as pas fait l'étape « toi ». Je n'ai accès ni à ton WordPress, ni à ta Play Console.

## 1. Page sur le site (la plus rapide, ~5 minutes)
1. Sur le site : Pages > Ajouter. Titre « Frigo Futé ».
2. Ajoute un bloc **HTML personnalisé** et colle **tout** le contenu de `page/frigo-fute-page.html`.
3. Aperçu (téléphone et ordinateur), puis Publier.
Conseil du cahier des charges : essaie d'abord sur une copie de test du site. La page n'envoie aucune donnée nulle part.

## 2. Application installable depuis le navigateur (PWA)
1. Dans l'hébergement du site (gestionnaire de fichiers ou FTP), crée un dossier `frigo-fute` à la racine du site.
2. Envoie-y le contenu de `frigo-fute-pwa.zip` (extrait : `index.html`, `sw.js`, `manifest.webmanifest`, dossier `img`…).
3. Ouvre `https://mamiefaitmaison.fr/frigo-fute/` sur Android avec Chrome : menu ⋮ > « Installer l'application ». Elle marche ensuite hors ligne.
Le site doit être en HTTPS. Cela ne touche ni WordPress, ni le thème, ni tes recettes.

## 3. APK à télécharger (GitHub)
Le dépôt est déjà public. Une release est créée automatiquement quand le fichier `RELEASE.txt` (numéro de version) est modifié (workflow `frigo-fute-release.yml`). Adresse : `https://github.com/YoutubeVieira/autovid-ai/releases`.
Sur le téléphone : ouvrir le fichier .apk, autoriser « sources inconnues » pour ce navigateur. Cet APK est signé avec une clé de TEST : plus tard, la version du Play Store (autre clé) ne s'installera pas par-dessus ; il faudra désinstaller l'ancienne.

## 4. Play Store : test interne (aujourd'hui) puis production (plus tard)
Un compte développeur personnel récent doit faire un **test fermé avec au moins 12 testeurs pendant 14 jours** avant la production (règle à vérifier dans ta Play Console). Le **test interne** (100 testeurs maximum, invités par e-mail) est disponible tout de suite.

Toi, une seule fois :
1. Crée une clé de signature sur ton PC (garde le fichier et les mots de passe en lieu sûr, ne les envoie à personne, ne les mets pas dans GitHub) :
   `keytool -genkeypair -v -keystore frigo-fute.keystore -alias frigofute -keyalg RSA -keysize 2048 -validity 10000`
2. Convertis-la en texte (PowerShell) : `[Convert]::ToBase64String([IO.File]::ReadAllBytes("frigo-fute.keystore")) | Set-Clipboard`
3. GitHub > dépôt > Settings > Secrets and variables > Actions > New repository secret. Crée : `FF_KEYSTORE_BASE64` (le texte copié), `FF_KEYSTORE_PASSWORD`, `FF_KEY_ALIAS` (`frigofute`), `FF_KEY_PASSWORD`.
4. Actions > « Frigo Futé – build Android » > Run workflow. Récupère l'artefact `frigo-fute-android` : il contient `app-release.aab`.
5. Play Console > Créer une application > « Frigo Futé » (gratuite). Fiches FR/EN/PT : `store/fiche-play-store.md`. Images : `store/icon-512.png`, `store/feature-graphic-1024x500.png`, `store/screenshots/{fr,en,pt}/`.
6. Politique de confidentialité : publie `store/privacy-policy.md` (avec ton nom et ton e-mail) sur une page du site et donne son adresse. Remplis aussi « Sécurité des données » (l'application ne collecte rien sans compte) et le classement du contenu.
7. Test > Test interne > Créer une version > envoie le `.aab` > ajoute les e-mails des testeurs > envoie le lien d'invitation.
