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
