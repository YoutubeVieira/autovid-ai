# Publier Frigo Futé sur le Play Store

L'appli Android est dans `app/` (interface web `app/www/` emballée avec Capacitor). Elle est hors-ligne et sans compte : elle ne dépend pas encore du plugin WordPress.

## 1. Obtenir l'AAB (sans installer Android Studio)
1. Sur GitHub : Actions → « Frigo Futé – build Android » → Run workflow. On récupère un **APK de test** dans les artefacts : à installer sur un téléphone pour essayer.
2. Pour l'AAB signé : créer une clé **une seule fois** et la sauvegarder hors du dépôt (la perdre = impossible de mettre à jour l'appli) :
   `keytool -genkeypair -v -keystore frigofute.keystore -alias frigofute -keyalg RSA -keysize 2048 -validity 10000`
   Puis ajouter dans GitHub → Settings → Secrets : `FF_KEYSTORE_BASE64` (`base64 -w0 frigofute.keystore`), `FF_KEYSTORE_PASSWORD`, `FF_KEY_ALIAS`, `FF_KEY_PASSWORD`. Relancer le workflow : l'AAB signé apparaît dans les artefacts.
   Active aussi « Play App Signing » dans la Play Console.

## 2. Play Console
- Compte développeur : 25 $ une fois. Les comptes personnels créés récemment doivent en général faire un **test fermé avec ≥12 testeurs pendant 14 jours** avant la production (règle à vérifier dans la console, elle évolue).
- Créer l'appli, importer l'AAB en test interne, puis fermé.
- Fiche : copier `store/fiche-play-store.md`, icône `store/icon-512.png`, bannière `store/feature-graphic-1024x500.png`, captures `store/screenshots/<langue>/`.
- Politique de confidentialité : héberger `store/privacy-policy.md` (compléter le responsable et l'e-mail).

## 3. À vérifier avant l'envoi (non fait ici)
- **Niveau d'API cible** : Capacitor 7 cible l'API 35. Google relève cette exigence chaque année : vérifier la valeur demandée aujourd'hui dans la Play Console, et monter Capacitor si besoin.
- Compilation Android réelle : non exécutée dans cet environnement (pas de SDK Android). Le premier lancement du workflow GitHub fera foi.
- Test sur un vrai téléphone (clavier, zones tactiles, mode sombre, rotation).

## 4. Suite prévue
Compte + synchronisation via le plugin WordPress (étapes 3–5), puis scanner de codes-barres (Open Food Facts), puis éventuellement une version Flutter.
