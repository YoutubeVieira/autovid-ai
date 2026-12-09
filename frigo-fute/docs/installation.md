# Installation (étape 2)
1. Sur un WordPress de **test** (jamais le site public), Extensions > Ajouter > Téléverser `frigo-fute.zip`, puis activer.
2. Vérifier : ouvrir `https://VOTRE-SITE/wp-json/frigo-fute/v1/health` → `{"data":{"status":"ok",...}}`.
3. Test local : `php tests/test-health.php` (testé ici avec PHP 8.3 ; non testé dans un vrai WordPress).
Prérequis : WordPress 6.0+, PHP 7.4+. Aucune dépendance premium.
## Suivi
Fait : squelette, activation avec contrôle PHP, /health, test. À faire : tables et migrations (étape 3), comptes (4), API (5).
