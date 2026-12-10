# Installation (étape 2)
1. Sur un WordPress de **test** (jamais le site public), Extensions > Ajouter > Téléverser `frigo-fute.zip`, puis activer.
2. Vérifier : ouvrir `https://VOTRE-SITE/wp-json/frigo-fute/v1/health` → `{"data":{"status":"ok",...}}`.
3. Test local : `php tests/test-health.php` (testé ici avec PHP 8.3 ; non testé dans un vrai WordPress).
Prérequis : WordPress 6.0+, PHP 7.4+. Aucune dépendance premium.
## Suivi
Fait : squelette, activation avec contrôle PHP, /health, test. À faire : tables et migrations (étape 3), comptes (4), API (5).

## Étape 3 – base de données (v0.0.3)
- À l'activation : création de `{préfixe}ff_categories`, `{préfixe}ff_items`, `{préfixe}ff_preferences` (dbDelta) + 9 catégories système.
- Mise à jour automatique si `ff_db_version` est inférieure à la version du plugin.
- Désinstallation : les données sont **conservées**, sauf si l'option `ff_delete_data_on_uninstall` est activée.
- Test : `php tests/test-database.php` (faux `$wpdb`, vérifie le SQL et l'idempotence ; **non exécuté sur un vrai MySQL** – à vérifier sur le site de test avec `SHOW TABLES LIKE '%ff_%'`).
- Reste à faire : comptes et sécurité (étape 4), API des aliments (étape 5).
