# Tests

| Commande | Ce qui est testé | Environnement |
|---|---|---|
| `php tests/test-health.php` | route /health | faux WordPress |
| `php tests/test-database.php` | schéma, migrations, idempotence | faux WordPress |
| `php tests/test-permissions.php` | accès anonyme, validation, limitation de débit | faux WordPress |
| `php tests/test-items.php` | aliments, catégories, préférences, isolation entre 2 comptes | SQLite (vrai SQL) |
| `php tests/test-shopping.php` | courses, isolation entre 2 comptes | SQLite |
| `php tests/test-app-token.php` | mots de passe d'application | faux WordPress |
| `node app/tools/test-sync.js` | synchronisation aliments + courses | faux serveur |
| `node app/tools/test-e2e.js` | application complète au format téléphone (35 contrôles) | Chromium |

Non testé : un vrai MySQL, un vrai WordPress, un vrai téléphone Android.

## Robots testeurs et téléphones virtuels (`app/tools/test-bots.js`)

`node tools/test-bots.js [nombre d'actions]` lance 4 téléphones virtuels (Pixel 7, Galaxy S9+, Pixel 5 en paysage, petit écran 320x568) en 3 langues. Sur chacun, un robot joue des touches, des onglets et des saisies hostiles au hasard (balises script, injection SQL, très longs textes, émojis, nombres absurdes), toujours dans le même ordre pour être reproductible. Il vérifie : écran de bienvenue, départ sans aucune donnée, aucune erreur JavaScript, données valides, aucun script exécuté, pas de débordement horizontal, pas de « NaN », fonctionnement hors ligne. Captures dans `/tmp/ff-bots`.

Limite : ce sont des navigateurs Chromium qui imitent la taille et le toucher d'un téléphone, pas un vrai Android. Il n'y a pas d'émulateur Android dans cet environnement ; l'APK doit être essayé sur un vrai téléphone.
