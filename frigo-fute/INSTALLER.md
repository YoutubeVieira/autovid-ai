# Installer Frigo Futé – guide PC (10 minutes)

Tout est dans le dépôt GitHub `YoutubeVieira/autovid-ai`, branche `ccr-ca377e9c-f2akm1`, dossier `frigo-fute/`.

## A. Récupérer les fichiers
1. Ouvre le dépôt sur GitHub, choisis la branche `ccr-ca377e9c-f2akm1`.
2. Code > Download ZIP, puis extrais-le sur ton PC.
3. Les deux fichiers utiles : `frigo-fute/frigo-fute.zip` (plugin WordPress) et `frigo-fute/app/www/index.html` (application).

## B. Voir l'application tout de suite (sans rien installer)
Double-clique sur `frigo-fute/app/www/index.html` (Chrome ou Edge). F12, puis l'icône téléphone pour la vue mobile. Les données restent dans le navigateur.

## C. Installer le plugin sur ton WordPress **de test**
1. Administration WordPress > Extensions > Ajouter > Téléverser une extension > `frigo-fute.zip` > Installer > Activer.
2. Réglages > Général : coche « Tout le monde peut s'inscrire » (rôle : Abonné).
3. Le site doit être en **HTTPS**.
4. Contrôle : ouvre `https://TON-SITE/wp-json/frigo-fute/v1/health`. Tu dois lire `"status":"ok"` et la version `0.0.7`.
5. Contrôle des tables (phpMyAdmin) : `SHOW TABLES LIKE '%ff_%';` doit renvoyer 5 tables.
6. Test à deux comptes : crée 2 comptes, ajoute un aliment avec le compte A, vérifie que B ne le voit pas.

## D. Obtenir l'application Android
1. GitHub > onglet **Actions** > « Frigo Futé – build Android » > Run workflow (branche `ccr-ca377e9c-f2akm1`).
2. Attends la fin (quelques minutes), ouvre l'exécution, télécharge l'artefact `frigo-fute-android` (APK de test).
3. Copie l'APK sur ton téléphone et installe-le (autorise les sources inconnues).
4. Profil > Compte (facultatif) : saisis l'adresse de ton site de test (https://…), ton e-mail et ton mot de passe pour synchroniser tes aliments.

## E. Publier sur le Play Store
Suis `frigo-fute/docs/publier-play-store.md` (clé de signature, secrets GitHub, Play Console). Textes et images : dossier `frigo-fute/store/`.

## En cas de problème
- `/health` renvoie 404 : Réglages > Permaliens > Enregistrer.
- Connexion de l'appli refusée : vérifie le HTTPS et que les « mots de passe d'application » ne sont pas désactivés par une extension de sécurité.
- Le workflow Android échoue : copie-moi le message d'erreur de l'onglet Actions.
